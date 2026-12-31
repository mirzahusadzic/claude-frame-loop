"""A piece of a frame of pieces, from the chain: its rows, the turns that declared it or its end, the files those
turns changed, the lines it changed itself, and its address, the digest by which its moment is known again. Nothing
here calls a model; git is asked through work, on the hooks' own snapshots."""

from __future__ import annotations

import collections
import functools
import itertools
import json
from pathlib import Path
from typing import Optional

from frameloop import beside, claims, compare, intent, ledger, machine, recoil, watch, words, work

UNSAID = "?"  # the owner of a line changed outside every piece's window: outside the plan, no piece's for good
# Before a plan's id, in owners an earlier release kept: a line changed while none of that plan's pieces was carried,
# then waiting for the next piece carried. No piece takes such a line now; it is no piece's, as UNSAID is. What waits
# now is kept by the log's rows (`waiting`).
PENDING = "+"
BESIDE = PENDING + UNSAID  # the owner of a line a call of another session changed, its turn beside this one's
BACK = PENDING + "<"  # the window in which what a split step did was undone (`_undone`)


def _nobody(tag) -> bool:
    """Whether a line is no piece's: changed outside every window, or kept as pending by an earlier release."""
    return tag == UNSAID or (isinstance(tag, str) and tag.startswith(PENDING))


def _unfollowed(tags) -> bool:
    """Whether a path's lines are not followed: held whole by the window that last changed it, or by no one known."""
    return tags == work.UNREAD or isinstance(tags, work.Whole)


def _lines_of(tags, cid: str) -> bool:
    """Whether a path's owners, followed line by line, give the piece a line."""
    return isinstance(tags, list) and cid in tags


def held_in(owners, cid: str) -> set:
    """The paths where owners give the piece a line, or a file held whole its own window last changed: as they are
    read, an owner a line, or as the chain keeps them, in runs."""
    found = set()
    for path, tags in owners.items() if isinstance(owners, dict) else owners or ():
        if isinstance(tags, work.Whole):
            mine = tags.by == cid
        else:
            mine = tags != work.UNREAD and any(
                cid in (tag if isinstance(tag, (list, tuple)) else (tag,)) for tag in tags
            )
        if mine:
            found.add(path)
    return found


def took(held: work.Chain, cid: str) -> bool:
    """Whether the newest turn's end gives the piece a path it had no line of before that turn."""
    ends = (snap.owners for snap in reversed(held.snaps) if snap.kind == "turn")  # each read only as it is asked for
    kept = (owners for owners in ends if owners is not None)
    return bool(held_in(next(kept, None), cid) - held_in(next(kept, None), cid))


def of(tree: claims.Tree, sets: Optional[dict] = None) -> dict:
    """Each piece of the tree's frames of pieces, by (place, its claim id): its words, its rows with its own first,
    and the commands that name it. With `sets`, a command the person ticked and another hand took out is kept too."""
    found: dict = {}
    sets = sets or {}
    for place, frame in tree.frames.items():
        for claim in frame["claims"]:
            piece = claims.piece_of(frame, claim)
            if piece is None:  # a row above the pieces: it stands by them, and is in none
                continue
            key = (place, claims.claim_id(place, piece, claims.plan_of(claim)))
            found.setdefault(key, {"words": piece, "rows": [], "holds": []})
            found[key]["rows"].append(claim)
        gone = [hold for hold in sets.get(place, {"holds": []})["holds"] if hold not in frame["holds"]]
        for hold in [*frame["holds"], *gone]:
            if "piece" in hold:  # a hold names its piece inside its own plan
                key = (place, claims.claim_id(place, hold["piece"], claims.plan_of(hold)))
                if key in found:
                    found[key]["holds"].append(hold)
    for piece in found.values():
        piece["rows"].sort(key=lambda claim: claim["narrows"] is not None)  # its own row first, the rest in order
    return found


def unfinished(tree: claims.Tree, sets: Optional[dict] = None) -> dict:
    """The pieces of `of` that later work may still open: those of each plan that did not finish (`finish`)."""
    return {key: each for key, each in of(tree, sets).items() if claims.plan_of(each["rows"][0]) not in tree.over}


class Owners(dict):
    """The owner of each line, by path, and what it was followed through."""

    windows: tuple = ()  # each window since the turn's end that kept them, as (whose, the tree it left)
    taken: dict = {}  # by path, each stretch taken out and not back, as a work.Cut
    adopted: dict = {}  # the piece that took in an earlier turn's edits, with the commit they began at
    beside: frozenset = frozenset()  # the paths only other sessions at work changed meanwhile, which they tell
    stood: dict = {}  # by path changed for no piece, the tree that holds it as it stood before its first such change
    walked: tuple = ()  # the tree and the owners its windows were followed from, where this turn's end worked them out

    def took(self, cid: str, path: str) -> list:
        """The digest of each stretch the piece's windows took out of a path and put nothing in the place of."""
        return [cut.said for cut in self.taken.get(path, ()) if cut.alone and cut.by == cid]

    def back(self, cid: str, path: str) -> list:
        """The digest of each stretch the piece's windows put other lines in the place of, and another put back."""
        return [cut.said for cut in self.taken.get(path, ()) if cut.said and not cut.alone and cut.by == cid]

    def gone(self, path: str) -> bool:
        """Whether a piece's window is known to have taken lines out of a path and put none there."""
        return any(cut.alone for cut in self.taken.get(path, ()))


def _read(snap) -> Owners:
    """The owners a turn's end kept, as they are followed on."""
    found = Owners({path: _expanded(runs) for path, runs in snap.owners})
    found.taken = dict(snap.taken)
    return found


def turns(held: work.Chain, cid: str) -> list[int]:
    """The turns of the chain that are the piece's: each turn's end whose session declared it, or declared it done."""
    return [n for n, snap in enumerate(held.snaps) if snap.kind == "turn" and (cid in snap.carries or cid in snap.done)]


def base(held: work.Chain, began: Optional[str], n: int) -> Optional[str]:
    """The tree a turn began from, the turn whose end is snapshot n of the chain: its session's prompt where the
    chain holds it, else the snapshot before it; None for the first snapshot of a chain."""
    at = base_at(held, began, n)
    return held.snaps[at].tree if at is not None else None


def base_at(held: work.Chain, began: Optional[str], n: int) -> Optional[int]:
    """Where in the chain the turn whose end is snapshot n began, as `base` has it; None for the first snapshot."""
    at = held.index(began)
    at = n - 1 if at is None else at
    return at if at >= 0 else None


def turn_paths(project: Path, where: Path, held: work.Chain, began: Optional[str], tree: str, n: int) -> list[str]:
    """The paths a turn changed, the turn whose end is snapshot n of the chain, or the next one with `tree`, from
    the tree it began from."""
    before = base(held, began, n)
    return work.changed(project, where, before, tree) if before is not None else []


def footprint(project: Path, where: Path, held: work.Chain, cid: str, more: list = ()) -> list[str]:
    """The piece's footprint: every path its turns changed, or left it a line of, with `more`, each once, sorted. Work
    set aside and landed again in its window reads as it did before the turn, so no change alone shows it."""
    found = set(more)
    for n in turns(held, cid):
        at = adopted_base(held, cid, n)
        found |= left_in(held.snaps[n], cid)
        found |= set(work.changed(project, where, held.snaps[at].tree, held.snaps[n].tree)) if at is not None else set()
    return sorted(found)


def _took_again(turn, cid: str) -> set:
    """The paths a piece took lines out of in a `turn`, a snapshot or the owners as one ends, that a split step had
    taken out before and that were back meanwhile (`_undone`): it began and ended without them, so no change shows
    it."""
    windows = turn.windows or ()
    since = next((n for n, (whose, _) in enumerate(windows) if whose == BACK), len(windows))
    again = {tree for _, tree in windows[since:]}
    cuts = dict(turn.taken or ()) if again else {}
    return {path for path, each in cuts.items() if any(cut.by == cid and cut.tree in again for cut in each)}


def left_in(snap, cid: str) -> set:
    """The paths a turn left a piece's work in though it may have changed none: a line it has there, or one it took out
    once more."""
    return held_in(snap.owners, cid) | _took_again(snap, cid)


def address(
    project: Path, where: Path, tree: str, place: str, piece: dict, paths: list, owners: Optional[dict] = None
) -> str:
    """The piece's address at a snapshot: its claim id, each row's id and step digest, and each path of its
    footprint that is its own. Where the owners are kept (`owners_at`, or `owners` as this turn's end leaves them), a
    path where the piece owns lines is the text of its own lines, run by run, so a sibling's window or a line outside
    every window leaves it where it was. A path held whole is the object the piece's own window last left there, else
    the one it was held by while no owner was known, so a change in another window or in none leaves it where it was
    too; it is not in it where neither is kept. One whose owner is not known is its object there, a path gone as
    none. A path where it owns no line, or a link, is not in it, as no work of its own lies there. What its windows
    took out of a path is in it too, until any of it is put back there: so taking more out moves it, and so does
    bringing a line back, one it put others in the place of too. Where no owners are kept, each path is its object.
    The same address is the same content under the same question."""
    rows = sorted([claims.row_id(place, each), claims.step_digest(each)] for each in piece["rows"])
    cid = claims.claim_id(place, piece["words"], claims.plan_of(piece["rows"][0]))
    owners = owners_at(project, where, tree) if owners is None else owners
    return claims.digest("piece", place, cid, rows, _parts(project, where, tree, cid, paths, owners))


def address_left(project: Path, where: Path, held: work.Chain, tree: str, cid: str, owners: Owners) -> str:
    """What a step no longer in its plan still has in the work at a snapshot, as `address` has it, with no row beside
    it, as none is asked of it any more: another where any line of it changed since."""
    return claims.digest("left", cid, _parts(project, where, tree, cid, footprint(project, where, held, cid), owners))


def _parts(project: Path, where: Path, tree: str, cid: str, paths: list, owners: Optional[dict]) -> list:
    """What an address holds of each path of a footprint, each part begun with its path (`address`)."""
    ids = work.trees(project, where, tree, list(paths)) if paths else {}
    found: list = []
    for path in paths:
        if owners is not None:
            cuts = ("taken", owners.took(cid, path)), ("back", owners.back(cid, path))
            found += [[path, kind, said] for kind, said in cuts if said]
        tags = work.UNREAD if owners is None else owners.get(path, work.UNREAD)
        if tags == work.UNREAD and owners is not None and owners.gone(path):
            continue  # gone, and known whose window took it
        if isinstance(tags, work.Whole):  # as its own window last left it, or as all held it while no owner was known
            left = dict(tags.left)
            held = cid if cid in left else work.UNREAD
            if held in left:
                found.append([path, left[held]])
            continue
        text = work.lines(project, where, tree, path) if tags != work.UNREAD else work.UNREAD
        if ids.get(path) is None and text not in ([], work.UNREAD):
            continue  # a link: its text is where it points, no work of its own (`work.trees`), so no line of the piece
        if text == work.UNREAD or len(text) != len(tags):
            found.append([path, ids.get(path)])
            continue
        # the place an earlier build kept the lines no window changed: empty, so an address it kept where there were
        # none stands, and a line outside every window opens no piece
        elif cid in tags:
            found.append([path, "lines", _texts(text, tags, cid), []])
    return found


def legacy_address(
    project: Path, where: Path, tree: str, place: str, piece: dict, paths: list, owners: Optional[dict] = None
) -> str:
    """The piece's address as the release before this one made it, kept to know a done it judged: each path of the
    footprint, and where the piece owns lines, a path is the text of its own lines and of every line no window changed.
    Only a piece of a frame of that release, of the joined plan, ever keeps such an address."""
    ids = work.trees(project, where, tree, list(paths)) if paths else {}
    rows = sorted([claims.claim_id(place, each["words"]), claims.step_digest(each)] for each in piece["rows"])
    cid = claims.claim_id(place, piece["words"])
    owners = owners_at(project, where, tree) if owners is None else owners
    if owners is not None:  # that release held a file whole by no owner
        owners = {path: work.UNREAD if _unfollowed(tags) else tags for path, tags in owners.items()}
    if owners is None or not any(tags != work.UNREAD and cid in tags for tags in owners.values()):
        return claims.digest("piece", place, cid, rows, [[path, ids.get(path)] for path in paths])
    found = []
    for path in paths:
        tags = owners.get(path, [])
        text = work.lines(project, where, tree, path) if tags and tags != work.UNREAD else []
        if tags == work.UNREAD or text == work.UNREAD or len(text) != len(tags):
            found.append([path, ids.get(path)])
            continue
        found.append([path, "lines", _texts(text, tags, cid), _texts(text, tags, UNSAID)])
    return claims.digest("piece", place, cid, rows, found)


def address_now(
    project: Path, where: Path, held: work.Chain, tree: str, place: str, piece: dict, paths: list, owners=None
) -> str:
    """The piece's address at a snapshot, to hold against what its last done kept: that done's address while the
    piece's own lines stand as that done's own turn kept them, by this release's rule, where that done kept the address
    the release before this one made, or where the piece only lost rows since; or as a turn's commands left them since
    that done (`left_by_commands`). So an upgrade opens no piece and asks for no review again, nor does a line outside
    every piece, nor what a check's command writes. Else its address now."""
    found = address(project, where, tree, place, piece, paths, owners)
    done = last_done(held, claims.claim_id(place, piece["words"], claims.plan_of(piece["rows"][0])))
    if done is None or done[1] in (None, found):
        return found
    cid = claims.claim_id(place, piece["words"], claims.plan_of(piece["rows"][0]))
    upto = sorted({path for n in turns(held, cid) if n <= done[0] for path in _turn_paths_of(project, where, held, n)})
    legacy, _ = _translated(project, where, held.snaps[done[0]], place, piece, upto)  # as that done saw its footprint
    _, then = _translated(project, where, held.snaps[done[0]], place, piece, paths)
    left = {dict(snap.left).get(cid) for snap in held.snaps[done[0] :]}  # as a turn's commands left it since
    stood = then == found and (legacy == done[1] or _less_since(where, held, place, piece, done[1]))
    return done[1] if stood or found in left else found


def _less_since(where: Path, held: work.Chain, place: str, piece: dict, address: str) -> bool:
    """Whether a piece only lost rows since its done at this address, as a plan laid out again took them out or an amend
    gave them to a command: the review kept there was asked every row it has now, and each other command it has held
    there. So what is left keeps the answers it had. The command an amend put there has its own result, once it ran
    (`mended`)."""
    from frameloop import review  # it reads the pieces, so it is reached only when asked

    said = review.kept(where, claims.plan_of(piece["rows"][0]), address)
    rows = {part["words"] for row in piece["rows"] for part in (row.get("ledger") or {}).get("parts") or []}
    asked = {row["words"] for row in said["rows"]} if said is not None else set()
    ran = kept(held)
    held_there = (checked_at(place, hold, address) in ran or _amended(hold) for hold in piece["holds"])
    return bool(asked) and rows <= asked and all(held_there)


def _amended(hold: dict) -> bool:
    return ledger.AMENDED.search((hold.get("ledger") or {}).get("id") or "") is not None


def left_by_commands(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    began: Optional[str],
    declared: set,
    now: str,
    after: str,
    owners: dict,
    followed: dict,
    addresses: dict,
    sets: Optional[dict] = None,
) -> dict:
    """By claim id, each piece at its done as a turn's commands began, done in this turn (`addresses`) or before, whose
    address their write moved, and the address they left it at, each line they changed no piece's (`follow`), its
    footprint with the turn's paths where the turn `declared` it, as the chain will read it. Kept with the turn, it
    reads as that done's (`address_now`), so what a check's command writes never opens a piece, whoever's command it
    is; a piece moved before the commands began is open all the same."""
    turn = len(held.snaps)
    found = {}
    for (place, cid), each in sorted(unfinished(tree, sets).items()):
        done = addresses.get(cid)
        if done is None:
            last = last_done(held, cid)
            if last is None or last[1] is None:
                continue
            if (
                address_now(project, where, held, now, place, each, footprint(project, where, held, cid), owners)
                != last[1]
            ):
                continue  # moved before the commands began: what moved it opens it
            done = last[1]
        since = getattr(owners, "adopted", {}).get(cid, began)
        more = turn_paths(project, where, held, since, after, turn) if cid in declared else []
        at = address(project, where, after, place, each, footprint(project, where, held, cid, more), followed)
        if at != done:
            found[cid] = at
    return found


def _turn_paths_of(project: Path, where: Path, held: work.Chain, n: int) -> list[str]:
    return turn_paths(project, where, held, held.snaps[n].began, held.snaps[n].tree, n)


_THEN: dict = {}  # by machine folder, done and piece's inputs: its address then by the rule before and by this one


def _kept_then(where: Path) -> dict:
    """Each address pair addresses.json keeps, by its key, only where the watch vouches for its bytes and each entry is
    a legacy address and an address of this release; an absent, torn, foreign or out-of-form record keeps none."""
    from frameloop import machine

    found: dict = {}
    try:
        raw = machine.mine(where, machine.ADDRESSES, machine.RECORD_BYTES)
        if watch.own(where, machine.ADDRESSES, raw, strict=True):
            held = claims.strict(raw.decode("utf-8"))
            if isinstance(held, dict):
                for key, pair in held.items():
                    if (
                        isinstance(pair, dict)
                        and set(pair) == {"legacy", "address"}
                        and all(isinstance(pair[field], str) for field in ("legacy", "address"))
                    ):
                        found[key] = (pair["legacy"], pair["address"])
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        pass
    return found


def _keep_then(where: Path, key: str, pair: tuple[str, str]) -> None:
    """Keeps an address pair by its key, merged under the watch's lock with what another process kept meanwhile, the
    newest ADDRESSES_KEEP; a record that cannot be written is let go, so the pair worked out stands."""
    from frameloop import machine

    merged: dict = {}

    def write() -> None:
        held = {each: found for each, found in _kept_then(where).items() if each != key}
        merged.update(list({**held, key: pair}.items())[-machine.ADDRESSES_KEEP :])
        machine.keep_json(
            where / machine.ADDRESSES,
            {each: {"legacy": found[0], "address": found[1]} for each, found in merged.items()},
        )

    try:
        watch.kept(where, (machine.ADDRESSES,), write, optional=True)
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge, machine.Locked):
        pass


def _translated(project: Path, where: Path, snap, place: str, piece: dict, paths: list) -> tuple[str, str]:
    """A piece's address at the snapshot of a done, by the rule of the release before this one and by this one's, each
    with the owners that done's own turn kept, as it was worked out then: the first to know a done that release kept,
    the second to hold the piece's own lines now against."""
    key = claims.digest(
        "address", 1, snap.commit, place, piece["words"], json.dumps(piece["rows"], sort_keys=True), list(paths)
    )
    cache = (str(where), key)
    if cache not in _THEN:
        found = _kept_then(where).get(key)
        if found is None:
            owners = _read(snap) if snap.owners is not None else None
            found = (
                legacy_address(project, where, snap.tree, place, piece, paths, owners),
                address(project, where, snap.tree, place, piece, paths, owners),
            )
            _keep_then(where, key, found)
        _THEN[cache] = found
    return _THEN[cache]


def own_paths(
    project: Path, where: Path, held: work.Chain, cid: str, tree: str, owners: Optional[Owners] = None
) -> Optional[frozenset]:
    """The paths a review of the piece takes as its own, as the owners at `tree` have them: each path where it owns a
    line or took lines out, and each path of its footprint whose lines no owner follows; none where it has neither, as
    its turns changed no line while it was carried. None only where no turn's end kept owners, so all of its turns'
    work is its own, as a chain of a release before owners has it."""
    owners = owners_at(project, where, tree) if owners is None else owners
    if owners is None:
        return None
    owned = {path for path, tags in owners.items() if _lines_of(tags, cid)}
    found = owned | set(_own(owners, cid, footprint(project, where, held, cid)))
    return frozenset(
        path
        for path in found
        if owners.took(cid, path) or not _blank_only(project, where, tree, owners.get(path), cid, path)
    )


def documents(
    project: Path, where: Path, held: work.Chain, cid: str, each: dict, prints: Optional[list] = None
) -> bool:
    """Whether the own work of a piece declared done is documents alone (intent.DOC): its own paths as its last turn
    left them, or its footprint, `prints` where given, where it owns no line, as a commit alone changes none. No review
    is sent a document, so such a piece is never reviewed: it stands by its commands alone, and never as passed. One a
    review answers for (`each`, as `of` gives it) that never changed a line is none, as the documents of its turns are
    another's, and nothing was done for its rows; nor is one whose code later steps replaced (`emptied`), done again
    with a page alone left of it."""
    at = turns(held, cid)[-1]
    then = owners_of(project, where, held, at)  # not whose the lines are now, as later work may have replaced its code
    own = own_paths(project, where, held, cid, held.snaps[at].tree, then)
    if not own and _reviewed(each) and not _changed_any(project, where, held, cid):
        return False
    paths = own or (footprint(project, where, held, cid) if prints is None else prints)
    if not paths or any(intent.kind(path) != intent.DOC for path in paths):
        return False
    return not (own and _reviewed(each) and emptied(project, where, held, cid, held.snaps[-1].tree) is not None)


def _reviewed(each: dict) -> bool:
    """Whether a review answers for a row of a piece, so more than its commands has to show it."""
    parts = [part for row in each["rows"] for part in (row.get("ledger") or {}).get("parts") or []]
    return any((part.get("check") or {}).get("how") in ledger.READ for part in parts)


def _changed_any(project: Path, where: Path, held: work.Chain, cid: str) -> bool:
    """Whether a window of the piece ever left it a line with text or took one out, whatever later work made of it."""
    return any(
        any(cut.by == cid for cuts in owners.taken.values() for cut in cuts)
        or any(not _blank_only(project, where, then, owners[path], cid, path) for path in held_in(owners, cid))
        for then, owners in _owned_at(project, where, held, cid, turns(held, cid))
    )


def to_read(project: Path, where: Path, tree: claims.Tree, held: work.Chain, judge: dict) -> dict:
    """Of the pieces to judge, by (place, claim id) with their addresses, those whose own work a review can read: a
    piece of documents alone is never reviewed, nor owed one."""
    pieced = of(tree)
    return {key: at for key, at in judge.items() if not documents(project, where, held, key[1], pieced[key])}


def _blank_only(project: Path, where: Path, tree: str, tags, cid: str, path: str) -> bool:
    """Whether every line the piece owns in a path followed line by line holds nothing but whitespace: a blank line it
    left beside what later work rewrote is no work of its own. A line that holds text keeps its indentation and its
    trailing spaces as its own. The owners kept for a tree are always in step with its text, a file that cannot be
    read line by line being held whole."""
    if not _lines_of(tags, cid):
        return False
    text = work.lines(project, where, tree, path)
    return all(not text[n].strip() for n, tag in enumerate(tags) if tag == cid)


def taken_by(project: Path, where: Path, held: work.Chain, cid: str, tree: str) -> list[str]:
    """Where later work rewrote or took out every line the piece's windows changed, so it owns none now (`own_paths`
    empty): the claim id of each piece whose window owns, at `tree`, a line put in place of one of its own, or took
    one of its own out, from the newest turn's end, or window of a turn, at which it owned any; for one that only took
    lines out, each that put them back. None where it still holds work of its own, or never changed a line."""
    if own_paths(project, where, held, cid, tree) != frozenset():
        return []
    now = owners_at(project, where, tree)
    for then, owners in _owned_at(project, where, held, cid):
        mine = {  # the newest of them at which it owned a line with text: blank ones are no work (`_blank_only`)
            path: tags
            for path, tags in owners.items()
            if _lines_of(tags, cid) and not _blank_only(project, where, then, tags, cid, path)
        }
        if mine:
            found: set = set()
            for path, tags in mine.items():
                old, new = work.lines(project, where, then, path), work.lines(project, where, tree, path)
                found |= _put_in(old, tags, new, now.get(path), cid)
                own = {line.strip() for line, tag in zip(old, tags) if tag == cid} - {""}
                cuts = now.taken.get(path, ())
                found |= {cut.by for cut in cuts if own & {line.strip() for line in _cut(project, where, path, cut)}}
            return sorted(found - {cid})
    mine = turns(held, cid)  # one that only took lines out never owned any: who put them back since
    back = moved_by(project, where, held, cid, mine[-1], len(held.snaps) - 1) if mine else None
    return sorted(by for by in (back or set()) - {cid} if by and not _nobody(by))


def _owned_at(project: Path, where: Path, held: work.Chain, cid: str, among: Optional[list] = None):
    """The work at each point of the chain at which the piece may have owned a line, the newest first, as (its tree,
    the owners there): each turn's end, of those `among` where given, and within a turn that carried it, where each
    window left the work, followed again from the owners the turn began with."""
    for n in reversed(range(len(held.snaps)) if among is None else among):
        snap = held.snaps[n]
        if snap.kind != "turn" or snap.owners is None:
            continue
        yield snap.tree, _read(snap)
        if any(whose == cid for whose, _ in snap.windows or ()):
            yield from reversed([after for _, _, after in _walk(project, where, snap.windows, *_walked(held, n))])


def _walked(held: work.Chain, n: int) -> tuple[Optional[str], Owners]:
    """The work and its owners the windows of the turn ending at snapshot `n` were followed from."""
    snap, began = held.snaps[n], walked_from(held, n)
    beside_it = _ended_since(held, began, n, snap.session) is not None  # another session's turn ended inside it
    return _kept_owners(held, began + beside_it if snap.adopted or beside_it else n)


def _walk(project: Path, where: Path, windows, tree: Optional[str], owners: Owners):
    """Each window of a turn, from the work and the owners it began with, as (whose, the two before it, the two it
    left)."""
    for whose, after in windows:
        left = _follow(project, where, owners, tree, after, whose)
        yield whose, (tree, owners), (after, left)
        tree, owners = after, left


def _walks(project: Path, where: Path, held: work.Chain, since: int, upto: int, turn: tuple = ()) -> Optional[list]:
    """Each window of the turns that ended after snapshot `since`, up to `upto`, and of a `turn` that ends now, as (its
    work, its owners), as `_walk` gives them. None where they do not lead to a turn's end, as one an earlier release
    kept with none. A turn the chain holds is followed once an event, as each step replaced since asks for it."""

    def walk(windows, tree, before) -> tuple:
        return tree, list(_walk(project, where, windows, tree, before))

    walks = []
    for n, snap in enumerate(held.snaps[: upto + 1]):
        if n > since and snap.kind == "turn":
            key = "turn", str(where), snap.commit, snap.windows  # a head nobody vouches for is read with none
            walks.append((snap.tree, *work.once(key, lambda n=n, w=snap.windows or (): walk(w, *_walked(held, n)))))
    if turn:
        walks.append((turn[0], *walk(turn[1].windows, *turn[1].walked)))
    found: list = []
    for end, tree, walked in walks:
        if (walked[-1][2][0] if walked else tree) != end:
            return None
        found += walked
    return found


def written_over(project: Path, where: Path, held: work.Chain, cid: str, now: str, owners: Owners) -> Optional[set]:
    """The pieces whose windows wrote over or took out every line of code with a letter or a digit that a piece held at
    its last done, as this turn's `owners` have the work: by claim id. None where it still holds code of its own or took
    lines out itself, where a change no piece made took one of them, or where a turn since kept no windows. So a piece
    later ones alone touched is told from one a hand undid. Its tests and documents say nothing here, left there or
    not, as no review is sent one."""
    done = last_done(held, cid)
    if done is None or _coded(project, where, held, cid, now, owners) is not False:
        return None
    return _takers(project, where, held, cid, done[0], (now, owners))


def _takers(project: Path, where: Path, held: work.Chain, cid: str, since: int, turn: tuple = ()) -> Optional[set]:
    """The pieces whose windows took code of a piece after snapshot `since`, by claim id; None where none did, where a
    change no piece made took some, or where the chain does not say, as an earlier release kept it."""
    walked = _walks(project, where, held, since, len(held.snaps) - 1, turn)
    paths = [path for path in footprint(project, where, held, cid) if _is_code(path)]
    takers = {
        whose
        for whose, (tree, before), (at, _) in walked or ()
        if whose != cid and any(_loses(project, where, cid, path, before, tree, at) for path in paths)
    }
    return takers if takers and not any(whose is None or _nobody(whose) for whose in takers) else None


def emptied(project: Path, where: Path, held: work.Chain, cid: str, now: str) -> Optional[int]:
    """Where in the chain a piece was last done with code of its own, all of which other pieces wrote over or took out
    since, so it holds none in the work at `now`; None where it holds some, or never did. Declared done again with
    nothing of its own to show, it is still that piece."""
    owners = owners_at(project, where, now)
    if owners is None or _coded(project, where, held, cid, now, owners) is not False:
        return None
    dones = [n for n, snap in enumerate(held.snaps) if cid in snap.done or cid in dict(snap.addresses)]
    for n in reversed(dones):
        gone = _gone_since(project, where, held, cid, n, now)
        if gone is not None:
            return n if gone and (n == dones[-1] or _takers(project, where, held, cid, n)) else None
    return None


def _gone_since(project: Path, where: Path, held: work.Chain, cid: str, n: int, now: str) -> Optional[bool]:
    """Whether nothing stands at `now` of the code a piece held at snapshot `n`; None where it held none. A file it held
    whole tells no line of its own from another's, so there each line its windows put in is looked for in the text; one
    with no lines to read says nothing."""
    tree, then = held.snaps[n].tree, owners_of(project, where, held, n)
    had = None
    for path in own_paths(project, where, held, cid, tree, then) or ():
        if not _is_code(path) or not _holds(project, where, tree, then, cid, path):
            continue
        if isinstance(then.get(path), work.Whole):
            stays = _put_stands(project, where, held, cid, path, n, now)
            if stays is None:
                continue
            if stays:
                return False
        had = True
    return had


def _put_stands(
    project: Path, where: Path, held: work.Chain, cid: str, path: str, upto: int, now: str
) -> Optional[bool]:
    """Whether a line with a letter or a digit that the windows of a piece put in a path, up to snapshot `upto`, stands
    in the work at `now`, more often than before them; None where the path has no lines to read, or they put none in."""
    first, put = None, collections.Counter()
    for n in (n for n in turns(held, cid) if n <= upto):
        tree = _walked(held, n)[0]
        for whose, after in held.snaps[n].windows or ((cid, held.snaps[n].tree),):
            sides = [[] if at is None else work.lines(project, where, at, path) for at in (tree, after)]
            if whose == cid and sides[0] != sides[1]:
                if work.UNREAD in sides:
                    return None
                old, new = map(collections.Counter, sides)
                first, put = old if first is None else first, put + (new - old)
            tree = after
    text = work.lines(project, where, now, path)
    mine = [line for line in put if _worded(line)]
    if text == work.UNREAD or not mine:
        return None
    stands = collections.Counter(text)
    return any(stands[line] > first[line] for line in mine)


def replacers(project: Path, where: Path, held: work.Chain, cid: str) -> frozenset:
    """The pieces whose windows put what stands now in the place of an `emptied` piece's code, by claim id: each that
    wrote over it (`_takers`), and in the place of one emptied itself, those that did. Fewer where the chain does not
    say, as an earlier release kept it."""
    now, found, left = held.snaps[-1].tree, set(), {cid}
    since = {}
    while left:
        one = left.pop()
        found.add(one)
        since[one] = emptied(project, where, held, one, now)
        if since[one] is not None:
            left |= (_takers(project, where, held, one, since[one]) or set()) - found
    return frozenset(one for one in found - {cid} if since[one] is None)


def _coded(project: Path, where: Path, held: work.Chain, cid: str, tree: str, owners: Owners) -> Optional[bool]:
    """Whether a piece holds code of its own in the work at `tree`, its tests and documents apart; None where no owners
    were kept, so nobody knows."""
    own = own_paths(project, where, held, cid, tree, owners)
    return (
        None if own is None else any(_holds(project, where, tree, owners, cid, path) for path in own if _is_code(path))
    )


def _is_code(path: str) -> bool:
    return intent.kind(path) not in (intent.TEST, intent.DOC)


def moved_by(
    project: Path, where: Path, held: work.Chain, cid: str, since: int, upto: int, turn: tuple = ()
) -> Optional[set]:
    """Whose windows changed what the address of a piece holds, from snapshot `since` of the chain to `upto` and to the
    end of a `turn` that ends now, as `_walks` takes them: claim ids, and what stands for a change of no piece. None
    where nobody knows whose its changes are."""
    walked, paths = _walks(project, where, held, since, upto, turn), footprint(project, where, held, cid)
    if walked is None:
        return None

    def parts(at: tuple) -> list:
        return _parts(project, where, at[0], cid, paths, at[1])

    return {
        whose
        for whose, before, after in walked
        if set(paths) & set(work.changed(project, where, before[0], after[0])) and parts(before) != parts(after)
    }


def changed_by(project: Path, where: Path, held: work.Chain, path: str, first: int) -> Optional[set]:
    """Whose windows changed a path since the turn ending at snapshot `first` began, up to the end of the chain: claim
    ids, and what stands for a change of no piece, less what a split step did being undone. None where nobody knows
    whose its changes are."""
    walked, began = _walks(project, where, held, first - 1, len(held.snaps) - 1), walked_from(held, first)
    if walked is None or began is None:
        return None
    tree = held.snaps[began].tree  # what changed before that is in no change a review of the turn is shown
    at = next((n for n, (_, before, _) in enumerate(walked) if before[0] == tree), 0)
    return {
        whose
        for whose, before, after in walked[at:]
        if whose != BACK and path in work.changed(project, where, before[0], after[0])
    }


def _holds(project: Path, where: Path, tree: str, owners: Owners, cid: str, path: str) -> bool:
    """Whether a path that is a piece's own holds work of it: more than lines of signs alone, as a bracket that every
    way to write the code keeps."""
    tags = owners.get(path)
    if owners.took(cid, path) or not _lines_of(tags, cid):
        return True
    text = work.lines(project, where, tree, path)
    return any(tag == cid and _worded(line) for line, tag in zip(text, tags))


def _worded(line: str) -> bool:
    return any(each.isalnum() for each in line)


def _loses(project: Path, where: Path, cid: str, path: str, owners: Owners, before: str, after: str) -> bool:
    """Whether a change of a path takes work of the piece from it: a line of its own with a letter or a digit, or a
    file it holds whole."""
    tags = owners.get(path)
    if isinstance(tags, work.Whole):
        return tags.by == cid and path in work.changed(project, where, before, after)
    if not _lines_of(tags, cid):
        return False
    old, new = work.lines(project, where, before, path), work.lines(project, where, after, path)
    return any(
        tag == cid and _worded(line)
        for kind, i1, i2, _, _ in _changed(where, path, (before, old), (after, new))
        if kind != "equal"
        for line, tag in zip(old[i1:i2], tags[i1:i2])
    )


def _put_in(old: list, olds: list, new, news, cid: str) -> set:
    """The pieces whose windows own, in `new`, a line put in place of one of `cid`'s in `old`: the window that last
    changed it, where the file is now held whole. Its owners there are followed line by line otherwise: a path gone, or
    whose owner is not known, is still the piece's own (`_own`), so it is never asked of one."""
    if isinstance(news, work.Whole):
        return {news.by} if owned(news) else set()
    found = set()
    for kind, i1, i2, j1, j2 in compare.opcodes(old, new):
        if kind == "replace" and cid in olds[i1:i2]:
            found |= {tag for tag in news[j1:j2] if tag is not None and not _nobody(tag)}
    return found


def _own(owners: Optional[dict], cid: str, paths) -> list:
    """The paths of a footprint that are the piece's own: each where it owns a line, each held whole whose window last
    changed it, each its window took lines out of, and each whose owner is not known, or that the owners no longer
    hold and no piece's window took out; every path where no owners are kept. A path its turns changed only while no
    piece was carried is not its own."""
    if owners is None:
        return list(paths)
    found = []
    for path in paths:
        tags = owners.get(path, () if owners.gone(path) else work.UNREAD)
        mine = tags == work.UNREAD or (tags.by == cid if isinstance(tags, work.Whole) else cid in tags)
        if mine or owners.took(cid, path):
            found.append(path)
    return found


def _whole(owners: Optional[dict], cid: str, paths: list) -> list:
    """The paths of a footprint the piece is known by whole: every one where no owners are kept, else those whose
    lines are not followed and whose owner is not known. Only there does any change to the file open it."""
    return list(paths) if owners is None else [path for path in paths if owners.get(path) == work.UNREAD]


def own_step(
    project: Path, where: Path, held: work.Chain, at: int, n: int, own: frozenset, mine: frozenset, every: bool = False
) -> tuple[str, str]:
    """The change of the turn from snapshot `at` to its end, snapshot n, as a review of the pieces `mine` takes it:
    their own paths alone, each file as the turn's end leaves it, and only their own stretches as they stood on the
    side before. Every other line, a sibling's or one changed while no piece was carried, as a pull or another hand
    leaves it, stands on both sides as it is at the end, context and never change, so the review reads the real
    file and their lines alone as its change, a file added whole across several windows among them. A line taken out
    is the change of the piece whose window took it (`_woven`). A path whose lines are not followed is the change's
    whole. Where the turn's end kept no owners, the turn's whole change. With `every`, turns of other pieces lie between
    the two, and their windows are walked too."""
    before, after = held.snaps[at].tree, held.snaps[n].tree
    if held.snaps[n].owners is None:
        return before, after
    windows = _windows(held, at, n, None if every else mine)
    olds, news = owners_of(project, where, held, at), owners_of(project, where, held, n)
    was_at, now_at = work.entries(project, where, before, sorted(own)), work.entries(project, where, after, sorted(own))
    was, now = {}, {}
    for path in sorted(own):
        there = was_at.get(path) or now_at.get(path)
        if there is None:  # neither at the start nor at the end, but maybe between the two (`_undone`)
            between = (work.entries(project, where, tree, [path]).get(path) for by, tree in windows or () if by == BACK)
            there = next((entry for entry in between if entry), None)
        if there is None:
            continue
        old, new = work.lines(project, where, before, path), work.lines(project, where, after, path)
        tags = [_tags(olds, path, old), _tags(news, path, new)]
        if isinstance(olds.get(path), work.Whole) and work.UNREAD not in (old, tags[1]):  # held whole till then
            tags[0] = _by_last(olds[path], old)
        texts = [(by, work.lines(project, where, tree, path)) for by, tree in windows or ()]
        shut = work.is_shut(old), work.is_shut(new)
        if shut[1]:  # nobody could read it at the end: as it was first read since
            later, tree = _until_read(project, where, held, n, path)
            now_at.update(work.entries(project, where, tree, [path]))
            texts, new = texts + later, later[-1][1] if later else new[1:]
        sides = [was_at.get(path), now_at.get(path)]
        if work.UNREAD in (new, *tags) or any(entry and work.KINDS.get(entry[0], "blob") != "blob" for entry in sides):
            now[path] = now_at.get(path)  # not followed line by line: the change's whole
            was.update({path: None} if shut[0] else {})
            was.update(_whole_before(project, where, [(None, before), *(windows or ())], path))
            continue
        if not texts or any(text == work.UNREAD for _, text in texts):  # none kept, as by an earlier release
            mine_old, mine_new = _mine(old, tags[0], new, tags[1], mine)
        else:
            closer = tags[0][0] if shut[0] else None
            mine_old, mine_new = _woven(old[shut[0] :], tags[0][shut[0] :], _read_in(texts, old, closer), mine), new
        if mine_old != old:
            kept = there[0], work.blob(project, where, "".join(mine_old))
            was[path] = kept if mine_old or not shut[0] else None
        if path in now_at or mine_new:
            mode = (now_at.get(path) or there)[0]
            now[path] = (mode, work.blob(project, where, "".join(mine_new)))
        else:
            now[path] = None
    return work.rewritten(project, where, before, was), work.rewritten(project, where, before, {**was, **now})


def _whole_before(project: Path, where: Path, windows: list, path: str) -> dict:
    """A file held whole as it was once what a split step did was last undone in it; nothing where none was."""
    found, last = {}, None
    for by, tree in windows if any(by == BACK for by, _ in windows) else ():
        entry = work.entries(project, where, tree, [path]).get(path)
        found, last = {path: entry} if by == BACK and entry != last else found, entry
    return found


def _until_read(project: Path, where: Path, held: work.Chain, n: int, path: str) -> tuple[list, str]:
    """A file nobody could read at snapshot n as each window after it leaves it, (whose, its lines), up to the first
    that could read it, with that one's tree; none, with the tree at n, where none could."""
    found = []
    for snap in held.snaps[n + 1 :]:
        for by, tree in snap.windows or ((None, snap.tree),):
            found.append((by, work.lines(project, where, tree, path)))
            if not work.is_shut(found[-1][1]):
                return found, tree
    return [], held.snaps[n].tree


def _read_in(texts: list, old: list, closer: Optional[str]) -> list:
    """The windows of a file, (whose, its lines), as they follow its lines `old`: each without the line over one nobody
    could read, and what stands once it is read again the piece's that last wrote it closed (`_writer`)."""
    found, line = [], old[:1] if work.is_shut(old) else []
    for by, text in texts:
        if work.is_shut(text):
            closer, line = closer if text[:1] == line else by, text[:1]
            found.append((by, text[1:]))
        else:
            found.append((_writer(closer, by, text), text))
            closer, line = None, []
    return found


def _writer(closer: Optional[str], owner: Optional[str], text: list) -> Optional[str]:
    """Whose the lines are that a file nobody could read shows once it is read, where they are not as they were last
    read: the piece's whose window last wrote it while it was closed, whoever opened it; else the window's it is read
    in, as is taking the file away."""
    return closer if text and closer is not None and not _nobody(closer) else owner


def _windows(held: work.Chain, at: int, n: int, mine: Optional[frozenset]) -> Optional[list]:
    """The windows of the turns of the pieces `mine`, of every turn with None, from snapshot `at` to snapshot n, in
    order, each (whose, the tree it left); None where a turn's end that changed anything kept none, or they do not lead
    to it, as of two sessions' turns at once, each walked from before the other's end. A turn that took in an earlier
    one's edits walked every window since that one began again, whosever, so none kept between the two is among
    them."""
    found: list = []
    whose = [turns(held, cid) for cid in mine] if mine is not None else [range(len(held.snaps))]
    for k in sorted({k for each in whose for k in each if at < k <= n and held.snaps[k].kind == "turn"}):
        began = walked_from(held, k)
        if held.snaps[k].windows is None:
            if began is not None and held.snaps[began].tree == held.snaps[k].tree:
                continue  # it changed nothing, as one that says done again
            return None
        since = began if held.snaps[k].adopted else k
        if found and since == k and began is not None and began < found[-1][0]:
            return None
        found = [(j, each) for j, each in found if since is None or j <= since]
        found += [(k, each) for each in held.snaps[k].windows]
    return [each for _, each in found] if found and found[-1][1][1] == held.snaps[n].tree else None


def _woven(old: list, olds: list, windows: list, mine: frozenset) -> list:
    """A file's lines before the pieces `mine` changed it, all else as the last window leaves it. Each line is followed
    from window to window with whose window put it in and whose took it out, so what another took out is in neither
    side, and what they took out is theirs whoever wrote it. A line of the project's own or theirs that another took
    out and they put back as it was is no change, nor is one they took out and another put back. One of another's that
    they took out and made again is theirs, so it stands after alone: on both sides, git's own diff may call it
    unchanged, and no other review has it, as it is no other piece's now. One no piece wrote stays on both."""
    first = [[line, None, None] for line in old]  # each line, whose window put it in, whose took it out
    found = there = list(first)
    for owner, new in windows:
        if new == [each[0] for each in there]:
            continue
        made, last = [], 0
        change = compare.opcodes([each[0] for each in there], new)
        at = [n for n, each in enumerate(found) if each[2] is None] + [len(found)]
        for kind, i1, i2, j1, j2 in change:
            if kind != "equal":
                for each in there[i1:i2]:
                    each[2] = owner
            made += found[last : at[i2]] + ([[line, owner, None] for line in new[j1:j2]] if kind != "equal" else [])
            last = at[i2]
        found = made + found[last:]
        there = [each for each in found if each[2] is None]
    same = [each[1:] for each in compare.opcodes(old, [each[0] for each in there]) if each[0] == "equal"]
    for i1, i2, j1, j2 in same:
        for tag, was, now in zip(olds[i1:i2], first[i1:i2], there[j1:j2]):
            if (tag is None or tag in mine) and was[2] is not None and was[2] not in mine and now[1] in mine:
                now[1] = None
            elif was[2] in mine and now[1] not in mine:
                was[2] = now[1]  # they took it out and another put it back as it was: no change of theirs
            elif was[2] in mine and tag is not None and tag not in mine:
                was[2] = tag
    made = {line for line, put, took in found if put in mine and took is None}
    before = []
    for line, put, took in found:
        again = took in mine and line in made and put is not None and not _nobody(put)
        if put not in mine and not again and (took is None or took in mine):
            before.append(line)
    return before


def _tags(owners: dict, path: str, text) -> list:
    """A path's owners in step with its lines, None for a line no window ever changed; UNREAD where they cannot be."""
    tags = owners.get(path)
    if text == work.UNREAD or _unfollowed(tags):
        return work.UNREAD
    tags = [None] * len(text) if tags is None else tags
    return tags if len(tags) == len(text) else work.UNREAD


def _mine(old: list, olds: list, new: list, news: list, mine: frozenset) -> tuple[list, list]:
    """A file's lines before and after a change, as the review of the pieces `mine` takes them: after, the file as the
    change leaves it; before, the same file with only their own stretches as they stood. Every other line stands on
    both sides as it is after, context and never change; a line the change took out is theirs to have taken where it
    was theirs or no window's, and stands nowhere else. A line that reads the same and is theirs now, where another
    window or none had last changed it, was set aside and landed again as theirs, so it stands after alone."""
    before: list = []
    for kind, i1, i2, j1, j2 in compare.opcodes(old, new):
        if kind == "equal":
            passed = [tag in mine and was is not None and was not in mine for was, tag in zip(olds[i1:i2], news[j1:j2])]
            before += [line for line, landed in zip(new[j1:j2], passed) if not landed]
        elif kind != "delete" and not any(tag in mine for tag in news[j1:j2]):
            before += new[j1:j2]
        elif kind == "delete":
            before += [line for line, tag in zip(old[i1:i2], olds[i1:i2]) if tag is None or tag in mine]
        else:
            before += old[i1:i2] + [line for line, tag in zip(new[j1:j2], news[j1:j2]) if tag not in mine]
    return before, list(new)


def owners_of(project: Path, where: Path, held: work.Chain, n: int) -> Owners:
    """The owner of each line at snapshot n of the chain: as its turn's end kept them, else as the newest turn's end
    before it kept them, followed to it, each line changed since UNSAID, as `turn_owners` began from them."""
    snap = held.snaps[n]
    if snap.kind == "turn" and snap.owners is not None:
        return _read(snap)
    tree, owners = _kept_owners(held, n + 1)
    return _follow(project, where, owners, tree, snap.tree, UNSAID) if tree is not None else owners


def _texts(text: list, tags: list, owner: str) -> list:
    """The lines of `owner`, run by run: a line of another between two of its own splits the run."""
    runs: list = []
    for n, (line, tag) in enumerate(zip(text, tags)):
        if tag != owner:
            continue
        if runs and n > 0 and tags[n - 1] == owner:
            runs[-1] += line
        else:
            runs.append(line)
    return runs


def done_addresses(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    finished: dict,
    began: Optional[str],
    now: str,
    owners: Optional[dict] = None,
) -> dict:
    """By claim id, the address of each piece this turn declared done, as this turn's end leaves its work: its
    footprint with this turn's own paths, and its own lines as `owners` has them, kept with the turn in the chain."""
    found = unfinished(tree)
    taken_in = getattr(owners, "adopted", {})
    mine = {
        cid: turn_paths(project, where, held, taken_in.get(cid, began), now, len(held.snaps)) for _, cid in finished
    }
    again = {cid: _took_again(owners, cid) if owners is not None else () for _, cid in finished}
    prints = {
        cid: footprint(project, where, held, cid, [*mine[cid], *held_in(owners, cid), *again[cid]])
        for _, cid in finished
    }
    return {
        cid: address(project, where, now, place, found[(place, cid)], prints[cid], owners)
        for place, cid in finished
        if (place, cid) in found
    }


def unmoved(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    changed: list,
    now: str,
    owners: dict,
    finished,
    sets: Optional[dict] = None,
) -> dict:
    """Each piece done in an earlier turn, with commands, whose files this turn changed and whose address is still
    its last done's, as no line of its own moved: by claim id, that address. A change to lines that are not its own may
    still break it, so each command of it that did not hold runs again now, and the others as its plan ends."""
    found, touched = {}, set(changed)
    for (place, cid), each in sorted(unfinished(tree, sets).items()):
        done = last_done(held, cid)
        if done is None or (place, cid) in finished or not each["holds"]:
            continue
        prints = footprint(project, where, held, cid)
        if touched & set(prints) and address_now(project, where, held, now, place, each, prints, owners) == done[1]:
            found[cid] = done[1]
    return found


def ending(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    now: str,
    owners: Owners,
    finished,
    stands,
    sets: Optional[dict] = None,
    here: Optional[dict] = None,
) -> dict:
    """Each step done in an earlier turn of a plan whose last step this turn declared done, by claim id with its last
    done's address: every other step of that plan stands done, as those of `stands` do, or was closed. Their commands
    run once more now, as each turn's end since ran those of its own steps alone. `here` holds the address of each
    step whose done is not in the chain yet."""
    plans, built, here = {}, {}, here or {}
    for (place, cid), each in sorted(unfinished(tree, sets).items()):
        plans.setdefault((place, claims.plan_of(each["rows"][0])), []).append((cid, each))
    found = {}
    for (place, _), mine in plans.items():
        if not any((place, cid) in finished for cid, _ in mine):
            continue
        earlier = {
            cid: (each, (0, here[cid]) if cid in here else last_done(held, cid))
            for cid, each in mine
            if (place, cid) not in finished and not closed(tree, place, each, built)
        }
        if all(
            done is not None
            and (
                cid in stands
                or cid in here
                or done[1]
                == address_now(project, where, held, now, place, each, footprint(project, where, held, cid), owners)
            )
            for cid, (each, done) in earlier.items()
        ):
            found.update({cid: done[1] for cid, (each, done) in earlier.items() if each["holds"]})
    return found


def tested_only(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    now: str,
    owners: dict,
    finished,
    carried=(),
    changed=(),
    sets: Optional[dict] = None,
    ticks: frozenset = frozenset(),
    passed=lambda place, each, address: False,
) -> dict:
    """Each piece done in an earlier turn whose address moved since that done through tests or documents alone, whose
    every row the person closed, by `ticks`, or that had `passed` there and all of whose code steps done since wrote
    over (`written_over`), by claim id: its done's address and its address now, the turn's `changed` paths in its
    footprint where the turn `carried` it. A path counts as moved where what the address holds of it did, so a
    sibling's lines in a file they share do not. No review is sent a test or a document, nor asked about a closed row,
    so the piece stands where its done left it and asks no review of its own again; its commands run once more as its
    plan ends, as a test is what they run, and one written over is then looked at once more (`wider.gone`)."""
    found, pieced = {}, unfinished(tree, sets)

    def ends(cid: str) -> bool:  # a step that wrote over another's lines is done, now or before, or left as done
        place, each = next(((key[0], each) for key, each in pieced.items() if key[1] == cid), (None, None))
        last = last_done(held, cid)
        if each is None or (place, cid) in finished or last is None:
            return (place, cid) in finished or last is not None
        return last[1] == address_now(
            project, where, held, now, place, each, footprint(project, where, held, cid), owners
        )

    for (place, cid), each in sorted(pieced.items()):
        done = last_done(held, cid)
        if done is None or done[1] is None or (place, cid) in finished:
            continue
        prints = footprint(project, where, held, cid, list(changed) if cid in carried else [])
        touched = bool(set(changed) & set(prints))  # what this turn's change touched: an earlier turn kept its own
        if not touched and not finished:
            continue
        at = address_now(project, where, held, now, place, each, prints, owners)
        if at == done[1]:
            continue
        if cid not in carried and passed(place, each, done[1]):
            takers = written_over(project, where, held, cid, now, owners)
            if takers and all(map(ends, takers)):
                found[cid] = (done[1], at)
                continue
        if not touched:
            continue
        was = _parts(project, where, held.snaps[done[0]].tree, cid, prints, owners_of(project, where, held, done[0]))
        stands = _parts(project, where, now, cid, prints, owners)
        moved = {each[0] for each in was if each not in stands} | {each[0] for each in stands if each not in was}
        unread = not any(map(_is_code, moved))
        if moved and (unread or all_closed(place, each, ticks)):
            found[cid] = (done[1], at)
    return found


def renewed(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    now: str,
    owners: Owners,
    finished,
    tested,
    carried,
    changed,
    sets: Optional[dict] = None,
) -> dict:
    """Each piece done in an earlier turn that only steps done now or before have changed since, by claim id with its
    address now: at this turn's end it is taken as done again, so its rows are reviewed as the work stands, and its
    commands run once more as its plan ends. One the turn declared done (`finished`) is so by its own word, one
    `tested` stands where its done left it (`tested_only`), and one still `carried` is not done. One another hand
    changed since, or a step not done yet, opens again as ever. Asked where the turn declared a piece done, or
    `changed` a file of the one moved."""
    pieced, built = unfinished(tree, sets), {}
    at, moved, stands = {}, {}, {*(cid for _, cid in finished), *tested}
    for (place, cid), each in sorted(pieced.items()):
        done = last_done(held, cid)
        if done is None or done[1] is None or cid in stands:
            continue
        prints = footprint(project, where, held, cid)
        at[cid] = address_now(project, where, held, now, place, each, prints, owners)
        if at[cid] == done[1] or closed(tree, place, each, built):
            stands.add(cid)
        elif cid not in carried and (finished or set(changed) & set(prints)):
            moved[cid] = moved_by(project, where, held, cid, done[0], len(held.snaps) - 1, (now, owners)) or {None}
    known = {cid for _, cid in pieced}
    stands |= {by for by in set().union(*moved.values()) - known if by and last_done(held, by)}  # of a plan that left
    while not all(by <= stands | moved.keys() - {cid} for cid, by in moved.items()):
        moved = {cid: by for cid, by in moved.items() if by <= stands | moved.keys() - {cid}}
    return {cid: at[cid] for cid in moved}


def all_closed(place: str, each: dict, ticks: frozenset) -> bool:
    """Whether the person closed every row of a piece as it stood, so none of it is ever reviewed again."""
    parts = [(row, part["words"]) for row in each["rows"] for part in (row.get("ledger") or {}).get("parts") or []]
    return bool(parts) and all(claims.part_tick(place, row, said) in ticks for row, said in parts)


def _steps(old: list, new: list) -> list:
    """A change between two texts as difflib's opcodes, the line over a file nobody can read (`work.SHUT`) set apart
    as an opcode `shut` of its own: it is no line of the file's, put in the place of one or taken out."""
    was, now = int(work.is_shut(old)), int(work.is_shut(new))
    found = compare.opcodes(old[was:], new[now:])
    moved = [(kind, i1 + was, i2 + was, j1 + now, j2 + now) for kind, i1, i2, j1, j2 in found]
    return [("shut", 0, was, 0, now), *moved] if was or now else moved


def _changed(where: Path, path: str, before: tuple, after: tuple) -> list:
    """The change of a path between two trees, each given with its lines there, as `_steps` gives it: worked out once an
    event, as each look at a step follows the same windows again."""
    return work.once(("change", str(where), path, before[0], after[0]), lambda: _steps(before[1], after[1]))


def _carry(tags: list, change: list, owner: Optional[str]) -> list:
    """Each line's owner after a change, given as difflib's opcodes: a line unchanged keeps its owner, and each line
    the change made is `owner`'s."""
    found: list = []
    for kind, i1, i2, j1, j2 in change:
        found += tags[i1:i2] if kind == "equal" else [owner] * (j2 - j1)
    return found


def _taken(
    project: Path, where: Path, path: str, held, sides: tuple, change: list, owner: Optional[str], split=frozenset()
) -> tuple:
    """What stands as taken out of a path after a change between two `sides`, each a tree and its lines: each stretch
    taken before, its place moved with the lines around it and grown over what is put there, less what the change put
    back there; and each the change took out or put others in the place of in a piece's window, blank ones aside. A
    line put back is back for one stretch alone: for one a step of `split` took out first, then for the window's own,
    then for the oldest."""
    (before, old), (_, new) = sides
    if not change:
        return tuple(held)  # empty before and after, as an emptied file taken away is
    left: dict = {}
    known: set = set()
    for n in sorted(range(len(held)), key=lambda n: (held[n].by not in split, held[n].by != owner)):
        cut, (first, last) = held[n], _moved(held[n], old, change)
        stands, slides = [cut], held[n].by in split
        if slides or _touched(cut, old, change):
            text = _cut(project, where, path, cut)
            plain = cut if cut.alone else cut._replace(said="")  # told as back only while it stands there
            out, mine, (first, last) = _put_back(plain, text, old, new, change, known, slides)
            known |= mine
            stands = stands if out is None else out
            if out not in (None, [plain]) and not cut.alone and owner != cut.by:  # its own window only undoes its own
                stands = [cut._replace(said=claims.digest("back", "".join(text)))]
        left[n] = [each._replace(first=first, last=last) for each in stands]
    found = [each for _, stands in sorted(left.items()) for each in stands]
    for n, (kind, i1, i2, _, _) in enumerate(change if owner is not None and not _nobody(owner) else ()):
        text = "".join(old[i1:i2])
        if kind in ("delete", "replace") and text.strip():
            alone, (first, last) = kind == "delete", _place(change, n, new)
            cut = work.Cut(first, last, owner, alone, before, i1, i2, claims.digest("taken", text) if alone else "")
            found += _still_out(cut, old[i1:i2], new, range(first, last))[0]
    return tuple(sorted(found, key=lambda each: each.first))


def _place(change: list, n: int, new: list) -> tuple[int, int]:
    """Where the nth opcode of a change lies in its new lines, with each one beside it but for blank lines, as which of
    them took the place of which is no more than how difflib tells it."""

    def apart(at: int) -> bool:
        kind, _, _, j1, j2 = change[at]
        return kind == "equal" and bool("".join(new[j1:j2]).strip())

    first, last = n, n
    while first > 0 and not apart(first - 1):
        first -= 1
    while last + 1 < len(change) and not apart(last + 1):
        last += 1
    return change[first][3], change[last][4]


def _wide(text: list, first: int, last: int) -> tuple[int, int]:
    """A place among lines with the blank ones around it, as code comes back past them too."""
    while first > 0 and not text[first - 1].strip():
        first -= 1
    while last < len(text) and not text[last].strip():
        last += 1
    return first, last


def _cut(project: Path, where: Path, path: str, cut: work.Cut) -> list:
    """The lines of a stretch taken out, from the tree it was taken out of; none where they can be read no more."""
    text = work.lines(project, where, cut.tree, path)
    return [] if text == work.UNREAD else text[cut.start : cut.end]


def _touched(cut: work.Cut, old: list, change: list) -> bool:
    """Whether a change of the lines `old` touches the place of a stretch taken out of them."""
    first, last = _wide(old, cut.first, cut.last)
    return any(kind != "equal" and i1 <= last and i2 >= first for kind, i1, i2, _, _ in change)


def _less_known(first: int, last: int, known: set) -> tuple[int, int]:
    """A place among lines less those at its ends that came back for another stretch: they are no part of this one."""
    while first < last and first in known:
        first += 1
    while first < last and last - 1 in known:
        last -= 1
    return first, last


def _put_back(
    cut: work.Cut, text: list, old: list, new: list, change: list, known: set, slides: bool
) -> tuple[Optional[list], set, tuple]:
    """What of a stretch is still out after a change of the lines `old`, None where the change is not at its place,
    which of the lines `new` are its own back again, none of those `known` as another's, and where its place is now.
    Beside lines that read as its own nobody can tell where it was taken out, as one brace of two. So where it `slides`,
    all of it back at any place it may be from is back, and what is put at one of them may lie in its place."""
    left, mine, at = None, set(), _moved(cut, old, change)
    if _touched(cut, old, change):
        (left, mine), at = _still_out(cut, text, new, range(*at), known), _less_known(*at, known)
    for step, edge in ((-1, cut.first), (1, cut.last)) if slides and left != [] else ():
        lines, by = text, min(step, 0)
        while lines and 0 <= edge + by < len(old) and old[edge + by] == lines[by]:
            lines, edge = lines[-step:] + lines[:-step], edge + step
            slid = cut._replace(first=edge, last=edge)
            if not _touched(slid, old, change):
                continue
            place = _moved(slid, old, change)
            out, its = _still_out(slid, lines, new, range(*place), known)
            if not out:
                return out, its, place
            if left is None:
                left, at = [cut], _less_known(*place, known)
    return left, mine, at


def _still_out(cut: work.Cut, text: list, new: list, place: range, known=frozenset()) -> tuple[list, set]:
    """What of a stretch, with its lines, is still out where `place` of the lines `new` is its place now, each run a
    stretch of its own, blank ones aside, and which of those lines are its own back again, none of those `known` as
    another's. A line is known as back whatever its indentation, and one that also stands elsewhere in the file says
    nothing, unless the stretch holds no other."""
    lines, there = [line.strip() for line in text], [None if n in known else new[n].strip() for n in place]
    said = set(lines) - {""}
    telling = said - {line.strip() for n, line in enumerate(new) if n not in place} or said
    if text and not telling & set(there):
        return [cut], set()
    runs = compare.opcodes(lines, there)
    out = [(i1, i2, "".join(text[i1:i2])) for kind, i1, i2, _, _ in runs if kind in ("delete", "replace")]
    left = [
        cut._replace(start=cut.start + i1, end=cut.start + i2, said=claims.digest("taken", said) if cut.alone else "")
        for i1, i2, said in out
        if said.strip()
    ]
    return left, {place[j] for kind, _, _, j1, j2 in runs if kind == "equal" for j in range(j1, j2) if there[j]}


def follow(project: Path, where: Path, owners: Owners, before: str, after: str) -> Owners:
    """The owners after a change no piece's window made, as a check's commands make at a turn's end: each line it
    changed no piece's (UNSAID), and a file held whole taken from every piece, each left where it was."""
    return _follow(project, where, owners, before, after, UNSAID)


def _follow(project: Path, where: Path, owners: Owners, before: str, after: str, owner: Optional[str]) -> Owners:
    """The owners after the work went from `before` to `after`, each line that changed `owner`'s; a path whose lines
    cannot be read, or whose owners are out of step with it, is no longer followed."""
    return _followed(project, where, owners, before, after, owner)[0]


def _followed(
    project: Path, where: Path, owners: Owners, before: str, after: str, owner: Optional[str], split=frozenset()
) -> tuple[Owners, list]:
    """The owners as `_follow` gives them, with the paths the change touched. A path not followed line by line is
    passed whole to `owner`, each former owner's object kept (`_passed`). What the steps of `split` took out is looked
    for wherever it may have stood (`_put_back`)."""
    found = Owners(owners)
    found.windows = getattr(owners, "windows", ())
    found.taken = dict(owners.taken)
    found.adopted = getattr(owners, "adopted", {})
    if before == after:
        return found, []
    found.windows += ((owner, after),)
    try:
        paths = work.changed(project, where, before, after)
    except work.GitFailed:  # a tree gone from the store, as when the chain began again: no line is followed past it
        found.update(dict.fromkeys(found, work.UNREAD))
        return found, []
    whole = []
    for path in paths:
        old, new, tags = (
            work.lines(project, where, before, path),
            work.lines(project, where, after, path),
            found.get(path),
        )
        if work.UNREAD in (old, new) or _unfollowed(tags) or (tags is not None and len(tags) != len(old)):
            whole.append(path)
        else:
            tags = [None] * len(old) if tags is None else tags
            read = work.is_shut(old) and not work.is_shut(new)
            sides = (before, old), (after, new)
            change, by = _changed(where, path, *sides), _writer(tags[0], owner, new) if read else owner
            found[path] = _carry(tags, change, by)
            found.taken[path] = _taken(project, where, path, found.taken.get(path, ()), sides, change, by, split)
            if not new:
                del found[path]
    objects = work.trees(project, where, after, whole) if whole else {}
    unknown = [path for path in whole if found.get(path) in (None, work.UNREAD)]
    was = work.trees(project, where, before, unknown) if unknown else {}
    for path in whole:
        found.taken.pop(path, None)  # its lines are followed no more, so neither is what was taken out of it
        found[path] = _passed(found.get(path), owner, objects.get(path), was.get(path))
    return found, paths


def _passed(tags, owner: Optional[str], obj: Optional[str], was: Optional[str] = None) -> work.Whole:
    """A path not followed line by line as a change in `owner`'s window leaves it: whole, `owner`'s, with the object
    it left there beside each former owner's, which stay as they were. A change in no piece's window takes it from
    every piece and leaves each where it was. Where its owner was not known, as an earlier build kept it, the object
    `was` it held before is kept under UNREAD, for each piece that held it then, so none of them opens either."""
    if isinstance(tags, work.Whole):
        left = dict(tags.left)
    elif tags == work.UNREAD or (tags is None and was is not None):
        left = {work.UNREAD: was}
    else:
        left = {}
    if owner is not None and not _nobody(owner):
        left[owner] = obj
    return work.Whole(owner, tuple(sorted(left.items())))


def owned(runs) -> bool:
    """Whether every line of a path, as the chain keeps its owners in runs, is a piece's: none changed outside every
    window and none waiting for its plan's next piece; for a path held whole, whether a piece's window last changed
    it; never for one whose owner is not known."""
    if isinstance(runs, work.Whole):
        return runs.by is not None and not _nobody(runs.by)
    return isinstance(runs, (list, tuple)) and not any(_nobody(tag) for tag in _expanded(runs))  # as kept or as read


def _expanded(runs) -> list:
    if _unfollowed(runs):
        return runs
    return [owner for owner, count in runs for _ in range(count)]


def stored(owners: dict) -> dict:
    """The owners as the chain keeps them: by path, runs of (owner, count), each path any piece or no window
    changed, one whose every line no window changed too, as a deletion leaves it, so it reads back as no piece's
    rather than not known (`address`); a path held whole as its `by` and `left`; or UNREAD."""
    found: dict = {}
    for path, tags in sorted(owners.items()):
        if tags == work.UNREAD:
            found[path] = work.UNREAD
            continue
        if isinstance(tags, work.Whole):
            found[path] = {"by": tags.by, "left": [list(pair) for pair in tags.left]}
            continue
        runs: list = []
        for tag in tags:
            if runs and runs[-1][0] == tag:
                runs[-1][1] += 1
            else:
                runs.append([tag, 1])
        if runs:
            found[path] = runs
    return found


def stored_cuts(project: Path, owners: Owners, tree: claims.Tree, sets: Optional[dict] = None, split=frozenset()):
    """What was taken out as the chain keeps it, by path: each stretch a piece took but one of a plan retired beside
    the frame, as that opens no more and every turn's end keeps them all again, while a plan whose file is only away,
    as on another branch, may come back; and each that left its path gone, whoever's, so the path still reads as
    taken out by a piece's window. What the steps `split` took out is still to be made again."""
    away = {cut.by for cuts in owners.taken.values() for cut in cuts} - {cid for _, cid in of(tree, sets)}
    retired = (away & claims.retired_steps(project)) - split if away else away
    found = {
        path: [cut for cut in cuts if cut.by not in retired or (cut.alone and path not in owners)]
        for path, cuts in owners.taken.items()
    }
    return {path: cuts for path, cuts in found.items() if cuts}


def _kept_owners(held: work.Chain, upto: int) -> tuple[Optional[str], Owners]:
    """The owners the newest turn's end before `upto` kept, at its tree; where none kept any, the tree of the
    newest turn's end, or of the first snapshot, with no line any piece's."""
    for snap in reversed(held.snaps[:upto]):
        if snap.kind == "turn" and snap.owners is not None:
            return snap.tree, _read(snap)
    turns_ = [snap for snap in held.snaps[:upto] if snap.kind == "turn"]
    first = turns_[-1] if turns_ else (held.snaps[0] if held.snaps else None)
    return (first.tree if first is not None else None), Owners()


def carried_on(rows: list, session: str) -> Optional[str]:
    """The piece a session's last marker in `rows` carries, where that marker carries and no done came after it: a
    carry lasts into the session's next turns until its done or the next carry. None otherwise."""
    mark = last_carry(rows, session)
    return mark.get("claim") if mark else None


def last_carry(rows: list, session: str) -> Optional[dict]:
    """The row of a session's last marker, where it carries (`carried_on`)."""
    marks = [row for row in rows if row.get("session") == session and row.get("event") == "marker"]
    return marks[-1] if marks and marks[-1].get("verb") == "carries" else None


def dropped(project: Path, owners: dict, tree: claims.Tree) -> frozenset:
    """The steps taken out of a plan that still stands (`claims.dropped_steps`) whose lines stand yet: what is made
    again of them is the step's that makes it."""
    return frozenset(_off_plan(project, {tag for held in owners.values() for tag in _makers(held)}, tree))


def split_steps(project: Path, where: Path, owners: Owners, tree: claims.Tree) -> frozenset:
    """Of the steps taken out of a plan that still stands, each too large to review, which a split took out and nobody
    read: whose lines stand yet, or which took lines out that are out yet, or whose window changed a file held whole,
    whoever changed it since."""
    tags = {tag for held in owners.values() for tag in (*_makers(held), *_left(held))}
    rows = _off_plan(project, tags | {cut.by for cuts in owners.taken.values() for cut in cuts}, tree)
    return frozenset(cid for cid, row in rows.items() if too_large(project, where, cid, claims.plan_of(row)))


def _off_plan(project: Path, tags: set, tree: claims.Tree) -> dict:
    """By its id, the row of each of some steps that was taken out of a plan that still stands."""
    strange = {tag for tag in tags if not _nobody(tag)} - {cid for _, cid in of(tree)}
    rows = claims.dropped_rows(project, tree.frames[""]) if strange and "" in tree.frames else {}
    return {cid: row for cid, row in rows.items() if cid in strange}


def too_large(project: Path, where: Path, cid: str, plan: str) -> bool:
    """Whether a step's change was past what a review reads at the newest address it was done at, as the review kept
    there says. A done of the very turn its split was approved in keeps no address, as the step had left the plan by
    that turn's end, and nobody read its work: it takes no refusal back."""
    from frameloop import review  # it reads the pieces, so it is reached only when asked

    ends = (dict(snap.addresses).get(cid) for snap in reversed(work.chain(project, where).snaps))
    at = next((each for each in ends if each is not None), None)
    return at is not None and "large" in (review.kept(where, plan, at) or {})


def left_of(project: Path, where: Path, held: work.Chain, tree: str, cid: str, owners: Owners) -> dict:
    """By path, where the lines of a step stand yet, by their numbers, and how many it took out are out yet, blank ones
    aside; None for a file held whole that its window changed, as nobody can say which lines of it are its own."""
    found: dict = {}
    for path in sorted({*owners, *owners.taken}):
        tags = owners.get(path)
        if isinstance(tags, work.Whole):
            if cid in dict(tags.left):
                found[path] = None
            continue
        cuts = [cut for cut in owners.taken.get(path, ()) if cut.by == cid]
        text = work.lines(project, where, tree, path) if cuts or _lines_of(tags, cid) else []
        if text == work.UNREAD:
            continue
        stands = [n for n, line in enumerate(text, 1) if tags and tags[n - 1] == cid and line.strip()]
        out = sum(_lost(project, where, held, path, cut, text) for cut in cuts)
        if stands or out:
            found[path] = (stands, out)
    return found


def _lost(project: Path, where: Path, held: work.Chain, path: str, cut: work.Cut, text: list) -> int:
    """How many lines of a stretch taken out of a file, now `text`, are out yet, whatever stands in their place: blank
    ones aside, and those of the piece's own making."""
    was, own = _cut(project, where, path, cut), _its_own(project, where, held, path, cut) or ()
    return sum(bool(was[n].strip()) and n not in own for n in _lines_out(cut, was, text))


def gained(owners: Owners, before: Owners, cid: str) -> bool:
    """Whether a step has a line, a file held whole or a stretch taken out that it had not where `before` tells whose
    each was, both of the same work: what another step made then, and it made again since."""
    for path in held_in(owners, cid):
        tags, then = owners[path], before.get(path)
        if not isinstance(tags, list) or not isinstance(then, list):
            if not held_in({path: then}, cid) if then is not None else True:
                return True
        elif any(tag == cid != old for tag, old in zip(tags, then)):
            return True
    took = ((collections.Counter(each.took(cid, path)) for each in (owners, before)) for path in owners.taken)
    return any(now - then for now, then in took)  # by how many, as two braces taken out read the same


def _left(tags) -> set:
    """The steps a file held whole was left by, whoever changed it since."""
    return {cid for cid, _ in tags.left} if isinstance(tags, work.Whole) else set()


def _makers(tags) -> set:
    """Whose lines a path holds, one held whole by whose window last changed it; none where that is not known."""
    if isinstance(tags, work.Whole):
        return {tags.by}
    return set() if tags == work.UNREAD else set(tags)


def waiting(rows: list, session: str, boundary: Optional[int], claim: Optional[str], tree: Optional[str]) -> list:
    """The session's own edits that the step it names now takes in, as the rows `rows` keep them (`hooks._strayed`):
    each made since its last marker, and since the newest approval, while no piece was carried. A carry of another piece
    that nothing was edited under, the work at `tree` still, hands on what it took in, so one named by mistake is put
    right. An earlier turn's own are among them, unless another session's turn ended since."""
    found, others = [], False
    for row in reversed(rows):
        if row.get("session") != session:
            others = others or machine.ends_turn(row)
        elif row.get("event") == "marker":
            if row.get("verb") != "carries" or row.get("tree") != tree or row.get("claim") == claim:
                break
        elif (machine.ends_turn(row) and others) or not watch.after(row, boundary):
            break
        elif row.get("event") == "stray" and isinstance(row.get("from"), str):
            found.append(row)
    return found[::-1]


def _taken_up(held: work.Chain, rows: list, session: str, boundary: Optional[int], last: int) -> tuple:
    """From where the turn's lines are followed: the index in `rows` of the turn's end before them, how many of `rows`
    tell where they began, and where the chain ends for them. Where the first piece the turn names takes in an earlier
    turn's edits (`waiting`), and all that ended since is the session's own, they are that turn's, with the piece and
    where that turn began in the chain."""
    own = last, len(rows), len(held.snaps), {}
    first = next((n for n in range(last + 1, len(rows)) if _marks(rows[n], session)), None)
    if first is None:
        return own
    late = waiting(rows[:first], session, boundary, rows[first].get("claim"), rows[first]["tree"])
    at = next((n for n, row in enumerate(rows) if late and row is late[0]), last + 1)
    if at > last:
        return own
    start = machine.turn_start(rows[:at], session)
    since = _began_at(held, rows[: at + 1], session, start, boundary)[1]
    ends = [n for n, snap in enumerate(held.snaps) if snap.kind == "turn" and since is not None and n > since]
    if not ends or any(held.snaps[n].session != session for n in ends):
        return own
    named = _named_next([row for row in rows[at:] if _marks(row, session)])
    return start, at + 1, ends[0], {named: held.snaps[since].commit}


DOES = ("prompt", "marker", "stray")  # the log's rows of what a session is asked and does in its turn


def _began_at(held: work.Chain, rows: list, session: str, last: int, boundary: Optional[int]) -> tuple:
    """Where the session's turn after the row `last` began, as its place in `rows` and in the chain: its first prompt
    since the newest approval, else its first, one in mid-work, after a marker, being none. With no prompt kept, as
    where its hook failed or another plugin's Stop hook sent the session on: the last snapshot kept before its first
    call or marker, or the newest where it made none, so no turn that had ended by then is walked again."""
    own = [n for n, row in enumerate(rows) if n > last and row.get("session") == session and row.get("event") in DOES]
    marked = next((n for n in own if rows[n]["event"] == "marker"), len(rows))
    asked = [n for n in own if n < marked and rows[n]["event"] == "prompt" and isinstance(rows[n].get("tree"), str)]
    if asked:
        at = next((n for n in asked if watch.after(rows[n], boundary)), asked[0])
        return at, held.index(rows[at].get("commit"))
    begun = rows[own[0]].get("begun") if own else None  # a call's row is logged as it ends: before it began
    for n in reversed(range(max(last, 0), own[0] if own else len(rows))):
        if rows[n].get("commit") and (begun is None or not watch.after(rows[n], begun - 1)):
            return n, held.index(rows[n]["commit"])
    return (last, None) if last >= 0 else (None, None)


def _found_at(rows: list, session: str, last: int, now: str) -> tuple[int, str]:
    """For a session's turn after the row `last` with no prompt kept: the last row before its first call or marker
    began, by its place, and the work as that found it, or as it is `now` where the turn made none. All it changed
    itself comes after, as its first change leaves a row whatever it carries (`hooks._strayed`)."""
    trees = [n for n, row in enumerate(rows) if isinstance(row.get("tree"), str)]
    own = next((n for n in trees if n > last and rows[n].get("session") == session and rows[n]["event"] in DOES), None)
    if own is None:
        return len(rows) - 1, now
    row, begun = rows[own], rows[own].get("begun")
    before = [n for n in range(own) if begun is None or not watch.after(rows[n], begun - 1)]
    at = before[-1] if before else -1
    if at < own - 1:  # others' calls ended while it ran: as the last row before it has the work
        return at, next((rows[n]["tree"] for n in reversed(trees) if n <= at), row["tree"])
    return at, row.get("from") or row.get("before") or row["tree"]


def found(rows: list, session: str, now: str) -> str:
    """The work as the first call of the session's turn that ends now found it, where that began with no prompt."""
    return _found_at(rows, session, machine.turn_start(rows, session), now)[1]


def began(held: work.Chain, rows: list, session: str, asked: Optional[str]) -> Optional[str]:
    """The snapshot the session's turn that ends now began at, by its commit: its first prompt's, `asked`, as the chain
    has it; where that prompt was not kept, or came in mid-work, the one `_began_at` finds, if earlier."""
    found = _began_at(held, rows, session, machine.turn_start(rows, session), None)[1], held.index(asked)
    known = [n for n in found if n is not None]
    return held.snaps[min(known)].commit if known else None


def _unattended(rows: list, busy: set) -> Optional[str]:
    """The work as the first prompt of the turns still open found it, those of the sessions `busy`: what changed since
    the last turn's end and before it, no session was at work for. None where that prompt came before that end."""
    ended = max((n for n, row in enumerate(rows) if machine.ends_turn(row)), default=-1)
    prompts = [
        next(n for n in range(machine.turn_start(rows, each) + 1, len(rows)) if _asks(rows[n], each)) for each in busy
    ]
    return rows[min(prompts)].get("tree") if min(prompts) > ended else None


def _asks(row: dict, session: str) -> bool:
    return row.get("event") == "prompt" and row.get("session") == session


def _marks(row: dict, session: str) -> bool:
    """Whether a row is a marker of the session's that named a piece, with the work as it stood."""
    return row.get("event") == "marker" and row.get("session") == session and isinstance(row.get("tree"), str)


def turn_owners(
    project: Path,
    where: Path,
    held: work.Chain,
    rows: list,
    session: str,
    now: str,
    stands: Optional[claims.Tree] = None,
    out: Optional[float] = None,
) -> tuple:
    """The owner of each line of the work as this turn's end leaves it: from the owners the last turn's end kept, each
    stretch of the work since then changes its lines for the piece whose window it lies in, from a `carries` marker of
    this session's to its next marker, a carry an earlier turn left standing holding the turn's start (`carried_on`).
    What changed before the turn's prompt is no turn's, UNSAID; where an approval follows the last turn and no prompt
    follows it, the proposal's tree stands as that prompt, so work before approval stays UNSAID. What the session's own
    calls changed while no piece was carried is the piece's that its next marker names (`waiting`), an earlier turn's
    too, read again from where that turn began, which `adopted` keeps with the piece; what else changed then, as by
    another hand, is UNSAID: no piece takes a line it did not carry or make. In the plans as they stand, `stands`, a
    line of a step replaced or split is the piece's that made it again (`_less`, `_undone`). A marker bounds a window by
    the snapshot it kept (`hooks._window`). What other sessions at work changed meanwhile is no change of this one's
    (`beside.parted`), a call of one still out since `out` among it, nor, with no prompt kept, what they changed before
    its first call (`_found_at`); and where a turn of theirs ended inside this one, the work is followed from before
    this one's, and each line that end left a piece stays that piece's (`_settled`). With them the windows walked
    (`Owners`), and each path that still holds work no piece took: work outside the plan, each as it stood before under
    `stood`."""
    boundary = watch.request_boundary(where)
    last, until, upto, adopted = _taken_up(held, rows, session, boundary, machine.turn_start(rows, session))
    strayed, earlier, stood = set(), set(), {}

    def at_work(n: int) -> set:  # the others in a turn of theirs, as the first `n` rows have it
        return beside.at_work(rows[:n]) - {session} - watch.left(where)

    at, since = _began_at(held, rows[:until], session, last, boundary)
    start = at if at is not None and watch.after(rows[at], boundary) else None
    ended = _ended_since(held, since, upto, session)  # another session's turn, inside this one
    tree, owners = _kept_owners(held, upto if ended is None else since + 1)
    if tree is None:
        return Owners(), frozenset()
    owners = _by_lines(project, where, held, owners, tree, stands) if stands is not None else owners
    began_with = tree, owners
    split = split_steps(project, where, owners, stands) if stands is not None else frozenset()
    replaced = dropped(project, owners, stands) - split if stands is not None else split
    base = _approved_base(rows[:until], boundary) if start is None else rows[start]["tree"]
    if start is not None and since is not None:
        base = held.snaps[since].tree  # a turn's end is kept as its commands left the work, which its row is not
    if base is not None:  # what changed before the turn began, or the approval where none follows it, is no turn's
        # those of another session at work as this turn began are for its own turn's end to tell, but what changed
        # before any of them began is no session's: whichever ends first tells it
        busy = at_work(start + 1) if start is not None else set()
        free = _unattended(rows[: start + 1], busy) if busy else base
        for left, told in ((free, strayed), (base, earlier)):
            if left is not None:
                owners, paths = _followed(project, where, owners, tree, left, UNSAID, split)
                told |= set(paths)
                stood = {**dict.fromkeys(paths, tree), **stood}
                tree = left
    if at is not None and (rows[at].get("event"), rows[at].get("session")) != ("prompt", session):
        # with no prompt kept, what others at work changed before the turn's first call is theirs as well
        call, found = _found_at(rows[:until], session, last, now)
        if at_work(call + 1):
            owners, paths = _followed(project, where, owners, tree, found, UNSAID, split)
            earlier |= set(paths)
            stood.update({path: stood.get(path, tree) for path in paths})
            start, tree = call, found
    first = boundary if start is None else watch.number(rows[start])
    walked = [row for row in rows[(last if start is None else start) + 1 :] if isinstance(row.get("tree"), str)]
    parted = beside.parted(project, where, rows, walked, session, tree, now, out, first)
    less = beside.held_at(project, where, tree, parted.alone)
    stood = {**dict.fromkeys(parted.left, tree), **stood}
    owners, tree = _followed(project, where, owners, tree, less, BESIDE, split)[0], less
    carried = carried_on(rows[: last + 1], session) or UNSAID
    shared = functools.partial(beside.held_at, project, where)
    for owner, after, over in _stretches(parted.rows, session, carried, boundary, tree, now, shared):
        if replaced and not _nobody(owner):
            less = _less(project, where, owners, tree, over, replaced)
            owners, tree = _followed(project, where, owners, tree, less, owner, split)[0], less
        if split and not _nobody(owner):
            owners, tree = _undone(project, where, held, owners, tree, (*over, after), split, owner)
        owners, paths = _followed(project, where, owners, tree, after, owner, split)
        if owner == UNSAID:
            strayed |= set(paths)
            stood = {**dict.fromkeys(paths, tree), **stood}
        tree = after
    if ended is not None:
        owners = _settled(project, where, owners, held.snaps[ended], now, replaced | split)
    owners.adopted, owners.stood, owners.walked = adopted, stood, began_with
    owners.beside = frozenset((parted.alone.keys() | earlier) - strayed - parted.left)
    told = parted.left | {path for path in strayed if not _theirs(owners.get(path))}
    return owners, frozenset(path for path in told if outside(owners, path))


def _by_lines(project: Path, where: Path, held: work.Chain, owners: Owners, tree: str, stands: claims.Tree) -> Owners:
    """The owners with each file held whole that can be read by its lines now, as an earlier release held one past its
    lower bound, followed by them again, each line its last window's. Only where every step that held it left with its
    plan, and, where one held it unknown, no step of the frame was done before: so none that is done opens by it."""
    whole = {path: _left(tags) for path, tags in owners.items() if isinstance(tags, work.Whole)}
    if not whole:
        return owners
    here = {cid for _, cid in of(stands)}
    gone = claims.retired_steps(project) - here
    if not any(last_done(held, cid) for cid in here):
        gone |= {work.UNREAD}
    for path in (path for path, holders in whole.items() if holders <= gone):
        lines = work.lines(project, where, tree, path)
        if lines != work.UNREAD:
            owners[path] = _by_last(owners[path], lines)
    return owners


def _by_last(tags: work.Whole, lines: list) -> list:
    """Each line of a file held whole till now as its last window's."""
    return [tags.by] * len(lines)


def _theirs(tags) -> bool:
    """Whether what no piece took of a path is another session's alone, for it to tell."""
    return isinstance(tags, list) and BESIDE in tags and not any(tag != BESIDE and _nobody(tag) for tag in tags)


def _ended_since(held: work.Chain, since: Optional[int], upto: int, session: str) -> Optional[int]:
    """Where in the chain the newest turn of another session ended that kept its owners, inside the turn that began at
    snapshot `since`; None where none did, or where this one began is not known."""
    ends = [
        n
        for n, snap in enumerate(held.snaps[:upto])
        if since is not None and n > since and snap.kind == "turn" and snap.owners is not None
    ]
    return ends[-1] if ends and held.snaps[ends[-1]].session != session else None


def _settled(project: Path, where: Path, owners: Owners, snap, now: str, gone: frozenset) -> Owners:
    """The owners this turn's own windows give, with what another session's turn that ended inside it, at `snap`, had
    settled: each line and each file held whole that it left a piece, and that stands yet, is still that piece's, and
    so is what it took out; but none of a step a split took out since."""

    def settled(tag) -> bool:
        return tag is not None and tag not in gone and not _nobody(tag)

    kept = _follow(project, where, _read(snap), snap.tree, now, UNSAID)
    for path, tags in kept.items():
        ours = owners.get(path)
        if isinstance(tags, work.Whole):
            left = {**dict(tags.left), **dict(ours.left if isinstance(ours, work.Whole) else ())}
            by = tags.by if settled(tags.by) or not isinstance(ours, work.Whole) else ours.by
            owners[path] = work.Whole(by, tuple(sorted(left.items())))
        elif isinstance(ours, list) and tags != work.UNREAD and len(ours) == len(tags):
            owners[path] = [tag if settled(tag) else own for tag, own in zip(tags, ours)]
        elif ours is None:
            owners[path] = tags
    for path, cuts in kept.taken.items():
        known = {cut[2:7] for cut in owners.taken.get(path, ())}
        more = [cut for cut in cuts if settled(cut.by) and cut[2:7] not in known]
        owners.taken[path] = tuple(sorted([*owners.taken.get(path, ()), *more], key=lambda each: each.first))
    return owners


def _less(project: Path, where: Path, owners: Owners, tree: str, over: tuple, gone: frozenset) -> str:
    """The work at `tree` less each line of the steps `gone` that was out at one of the trees `over`: what one stretch
    set aside of them, so that what it made again is its own, and every other line stays as it stood."""
    files: dict = {}
    paths = sorted(path for path, tags in owners.items() if over and _makers(tags) & gone)
    there = work.entries(project, where, tree, paths) if paths else {}
    for path in (path for path in paths if path in there):
        tags, old = owners[path], work.lines(project, where, tree, path)
        if isinstance(tags, work.Whole):
            if any(work.entries(project, where, each, [path]).get(path) != there[path] for each in over):
                files[path] = None
            continue
        if old == work.UNREAD or len(old) != len(tags):
            continue
        texts = [text for text in (work.lines(project, where, each, path) for each in over) if text != work.UNREAD]
        out = _out(old, texts, {n for n, tag in enumerate(tags) if tag in gone})
        if out:
            left = "".join(line for n, line in enumerate(old) if n not in out)
            files[path] = (there[path][0], work.blob(project, where, left)) if left else None
    return work.rewritten(project, where, tree, files)


def _undone(
    project: Path, where: Path, held: work.Chain, owners: Owners, tree: str, over: tuple, gone: frozenset, owner: str
) -> tuple[Owners, str]:
    """The owners and the work at `tree` as if the steps `gone` had never done what one of the trees `over` had undone
    of theirs: each line of theirs that was out there is out, and what they took out and was back there stands in its
    place again, no piece's. So what the stretch of `owner` made again or took out again is its own, and its review
    reads that; every other line stays as it stood, but its own that were out there as well, and another step's that
    reads as one of theirs."""
    files, whose, cuts = {}, {}, {}
    theirs = {path for path, tags in owners.items() if (_makers(tags) | _left(tags)) & gone}
    theirs |= {path for path, each in owners.taken.items() if any(cut.by in gone for cut in each)}
    paths, trees = sorted(theirs), list(dict.fromkeys((tree, *over)))
    stood = [work.entries(project, where, each, paths) for each in trees] if paths else []
    for path in paths:
        tags, there = owners.get(path), [found.get(path) for found in stood]
        if isinstance(tags, work.Whole):
            if any(entry != there[0] for entry in there):
                files[path] = _before(project, where, held, _left(tags) & gone, path)
                whose[path] = work.Whole(None, tuple(pair for pair in tags.left if pair[0] not in gone))
            continue
        old = work.lines(project, where, tree, path)
        tags = [None] * len(old) if tags is None else tags
        if old == work.UNREAD or tags == work.UNREAD or len(old) != len(tags):
            continue
        texts = [text for text in (work.lines(project, where, each, path) for each in trees[1:]) if text != work.UNREAD]
        out = _out(old, texts, {n for n, tag in enumerate(tags) if tag in gone})
        back = _back(project, where, held, path, old, texts, [c for c in owners.taken.get(path, ()) if c.by in gone])
        if out or any(there for *_, there in back):
            alike = {old[n] for n in out if old[n].strip()}  # nobody can tell which of these was made again
            steps = {n for n, tag in enumerate(tags) if tag == owner or (old[n] in alike and not _nobody(tag))}
            out |= _out(old, texts, steps)
            others = [cut for cut in owners.taken.get(path, ()) if cut.by not in gone]
            made, whose[path], cuts[path] = _remade(old, tags, out, back, others)
            entry = next(found for found in there if found is not None)
            files[path] = (entry[0], work.blob(project, where, "".join(made))) if made else None
    if not files:
        return owners, tree
    undone, found = work.rewritten(project, where, tree, files), Owners(owners)  # each line known, so none compared
    found.windows, found.adopted = (*owners.windows, (BACK, undone)), owners.adopted
    found.taken = {
        **owners.taken,
        **{path: tuple(sorted(each, key=lambda cut: cut.first)) for path, each in cuts.items()},
    }
    for path, tags in whose.items():
        found[path] = tags
        if not tags:
            del found[path]
    return found, undone


def _before(project: Path, where: Path, held: work.Chain, cids: frozenset, path: str) -> Optional[tuple]:
    """A file's entry, its mode and object, as the first turn of any of some steps began; None where it had none."""
    firsts = [(n, cid) for cid in cids for n in turns(held, cid)[:1]]
    at = adopted_base(held, min(firsts)[1], min(firsts)[0]) if firsts else None
    return work.entries(project, where, held.snaps[at].tree, [path]).get(path) if at is not None else None


def _out(old: list, texts: list, mine: set) -> set:
    """Which of some lines of a text, by their place, any of the `texts` it went over leaves out."""
    found: set = set()
    for text in sorted(texts, key=len):  # the least first: once each of them was out, no more is compared
        if found == mine:
            break
        found |= _missing(old, text) & mine
    return found


def _back(project: Path, where: Path, held: work.Chain, path: str, old: list, texts: list, cuts: list) -> list:
    """Of each stretch a split step took out of a file, now `old`, its lines, those of them that are out yet, by their
    place in it, and of these the ones that were back in any of the `texts` it went over: none of what may have been
    that step's own work, as nobody has read that."""
    found, went = [], [(each, _between(old, each), set()) for each in texts if cuts]
    for cut in cuts:
        text, there = _cut(project, where, path, cut), set()
        out = _lines_out(cut, text, old)
        for each, change, known in went:  # what is back in one of them is so for one stretch alone
            left, mine, _ = _put_back(cut._replace(alone=True), text, old, each, change, known, True)
            known |= mine
            there |= out - _places(cut, left) if left is not None else set()
        own = _its_own(project, where, held, path, cut) if there else ()
        found.append((cut, text, out, there - set(own) if own is not None else set()))
    return found


def _lines_out(cut: work.Cut, text: list, new: list) -> set:
    """Which lines of a stretch, by their place in it, are out of the lines `new`, whatever stands at its place."""
    return _places(cut, _still_out(cut._replace(alone=True), text, new, range(cut.first, cut.last))[0])


def _places(cut: work.Cut, left: list) -> set:
    """The lines of a stretch in what is left of it, by their place in the stretch."""
    return {n - cut.start for each in left for n in range(each.start, each.end)}


def _remade(old: list, tags: list, out: set, back: list, others: list) -> tuple[list, list, list]:
    """A file's lines `old` less those `out` and with each that is `back` in its place, whose each line then is, and
    each stretch that is still out at its very place, blank ones aside, the `others` as they are."""
    made, whose, cuts, starts, ends = [], [], [], [], []
    for n in range(len(old) + 1):
        starts.append(len(made))
        for cut, text, gone, there in back:
            if cut.first != n:
                continue
            runs = itertools.groupby(range(len(text)), key=lambda k, gone=gone, there=there: (k in gone, k in there))
            for (is_out, is_back), run in ((state, list(run)) for state, run in runs):
                left = "".join(text[k] for k in run)
                if is_back:
                    made, whose = [*made, *(text[k] for k in run)], [*whose, *([None] * len(run))]
                elif is_out and left.strip():
                    said = claims.digest("taken", left) if cut.alone else ""
                    at = dict(first=len(made), last=len(made), start=cut.start + run[0], end=cut.start + run[-1] + 1)
                    cuts.append(cut._replace(**at, said=said))
        ends.append(len(made))
        if n < len(old) and n not in out:
            made.append(old[n])
            whose.append(tags[n])
    for cut in others:
        first = ends[cut.first] if cut.first == cut.last else starts[cut.first]
        cuts.append(cut._replace(first=first, last=ends[cut.last]))
    return made, whose, cuts


def _moved(cut: work.Cut, old: list, change: list) -> tuple[int, int]:
    """Where the place of a stretch taken out lies after a change of the lines `old`, grown over what is put there."""
    if not change:
        return cut.first, cut.last
    first, last = _wide(old, cut.first, cut.last)
    here = [each for each in change if each[1] <= last and each[2] >= first]
    (kind, i1, _, j1, _), (kind_, i1_, _, j1_, j2_) = here[0], here[-1]
    return j1 + first - i1 if kind == "equal" else j1, j1_ + last - i1_ if kind_ == "equal" else j2_


def _its_own(project: Path, where: Path, held: work.Chain, path: str, cut: work.Cut) -> Optional[set]:
    """Which lines of a stretch, by their place in it, are of the piece's own making that took them out, as where it set
    its own work aside: those it had as the turn began that took them out, and those that turn put in. None where no
    turn tells."""
    for n in turns(held, cut.by):
        if any(each.by == cut.by and each.tree == cut.tree for each in dict(held.snaps[n].taken or ()).get(path, ())):
            at = adopted_base(held, cut.by, n)
            break
    else:
        return None
    text = work.lines(project, where, cut.tree, path)
    was = work.lines(project, where, held.snaps[at].tree, path) if at is not None else work.UNREAD
    tags = _tags(owners_of(project, where, held, at), path, was) if at is not None else work.UNREAD
    if work.UNREAD in (text, was, tags):
        return None
    mine = _carry([tag == cut.by for tag in tags], _steps(was, text), True)
    return {n for n, its in enumerate(mine[cut.start : cut.end]) if its}


def _missing(old: list, new: list) -> set:
    """Which lines of a text, by their place, another leaves out."""
    return {n for kind, i1, i2, _, _ in _between(old, new) if kind != "equal" for n in range(i1, i2)}


def _between(old: list, new: list) -> list:
    """A change between two texts as `_steps` gives it. What both begin and end with stays, so only what lies between is
    compared: a large file is quick where all that differs lies in one place."""
    first, last, most = 0, 0, min(len(old), len(new))
    while first < most and old[first] == new[first]:
        first += 1
    while last < most - first and old[-1 - last] == new[-1 - last]:
        last += 1
    was, now = len(old) - last, len(new) - last
    change = [(kind, *(first + n for n in at)) for kind, *at in _steps(old[first:was], new[first:now])]
    ends = [("equal", 0, first, 0, first)] if first else [], [("equal", was, len(old), now, len(new))] if last else []
    return [*ends[0], *change, *ends[1]]


def _stretches(rows: list, session: str, owner: str, boundary: Optional[int], tree: str, now: str, shared) -> list:
    """The stretches of the work from `tree` to `now` by a session's rows, each (whose, the tree it left, the trees it
    went over). A piece's runs from its `carries` to the next marker, `owner`'s until the first. What the session's own
    calls changed while none was carried is the next piece's named (`_named_next`), and the rest UNSAID. Two in a row
    of one piece are one, so what it put away and brought back is no change. A path another session at work changed too
    is followed by each call that changed it, as its row keeps it `shared`, the other's change BESIDE."""
    found: list = []

    def until(after: str, whose: str) -> None:
        if after == (found[-1][1] if found else tree):
            return
        over = ()
        if found and found[-1][0] == whose:
            _, left, before = found.pop()
            over = (*before, left)
        found.append((whose, after, over))

    for n, row in enumerate(rows):
        own = row.get("session") == session
        for files, whose in zip(row.get("shared", ()), (BESIDE, owner) if own else (owner, BESIDE)):
            until(shared(found[-1][1] if found else tree, files), whose)
        if not own:
            continue
        if row.get("event") == "marker":
            until(row["tree"], owner)
            owner = row.get("claim") if row.get("verb") == "carries" else UNSAID
        elif owner == UNSAID and isinstance(row.get("from"), str) and _still_named(row, rows[n + 1 :], boundary):
            until(row["from"], UNSAID)  # another hand's, before the call that made the rest
            until(row["tree"], _named_next([each for each in rows[n + 1 :] if each.get("session") == session]))
        elif owner != UNSAID and row.get("event") == "stray":
            until(row["tree"], owner)
    until(now, owner)
    return found


def _still_named(row: dict, rows: list, boundary: Optional[int]) -> bool:
    """Whether the marker that comes next among a session's `rows` takes in what a call before it changed: no plan was
    approved between the two, as one another session proposed."""
    marks = [each for each in rows if _marks(each, row.get("session"))]
    return watch.after(row, boundary) or bool(marks and not watch.after(marks[0], boundary))


def _named_next(rows: list) -> str:
    """The piece the first marker among a session's `rows` names, one a carry with nothing edited under it handed on
    passed over; UNSAID where none names one."""
    markers = [row for row in rows if row.get("event") == "marker"]
    for n, row in enumerate(markers):
        after = markers[n + 1] if n + 1 < len(markers) else None
        if row.get("verb") != "carries" or after is None or after["tree"] != row["tree"]:
            return row.get("claim") or UNSAID
    return UNSAID


def _approved_base(rows: list, boundary: Optional[int]) -> Optional[str]:
    """The tree of the newest proposal before an approval that follows the last turn: where no prompt follows approval,
    that is the work the person had before it. None where no such proposal is kept."""
    if boundary is None:
        return None
    for row in reversed(rows):
        if machine.ends_turn(row):
            return None
        anchor = row.get("watch")
        if (
            row.get("event") == "proposal"
            and isinstance(row.get("tree"), str)
            and isinstance(anchor, dict)
            and type(anchor.get("n")) is int
            and anchor["n"] <= boundary
        ):
            return row["tree"]
    return None


def adopted_base(held: work.Chain, cid: str, n: int) -> Optional[int]:
    """Where a piece's work in the turn ending at snapshot n began: the prompt of the turn whose edits it took in then
    (`turn_owners`), or of its plan's pending work, as an earlier release kept it; else where the turn began
    (`base_at`)."""
    since = dict(held.snaps[n].adopted).get(cid)
    at = held.index(since) if since is not None else None
    return at if at is not None else base_at(held, held.snaps[n].began, n)


def walked_from(held: work.Chain, n: int) -> Optional[int]:
    """Where in the chain the windows of the turn ending at snapshot n begin, for each piece of it alike: the prompt of
    the earliest turn whose edits a piece took in then, else where the turn began (`base_at`)."""
    since = [at for at in (held.index(commit) for _, commit in held.snaps[n].adopted) if at is not None]
    return min(since) if since else base_at(held, held.snaps[n].began, n)


def outside(owners: Optional[dict], path: str) -> bool:
    """Whether a path told outside the plan still holds work no piece took: a line no window changed, a file held whole
    whose last change no piece's window made, lines whose owner is not known, or none the owners hold, as a file gone.
    Where no owners are kept, it is told as it was."""
    tags = None if owners is None else owners.get(path)
    if isinstance(tags, work.Whole):
        return not owned(tags)
    return tags is None or tags == work.UNREAD or any(_nobody(tag) for tag in tags)


def as_stood(project: Path, where: Path, owners: Optional[Owners], path: str, was: Optional[str], now: str) -> bool:
    """Whether a file changed for no piece holds no such change any more, though a piece has changed it since: from how
    it stood before, `was`, to `now`, each its mode and object, every line put in is a piece's own, and every line gone
    is one a piece took out there. False where its lines are not followed, or cannot be read."""
    tags = (owners or {}).get(path)
    if not isinstance(tags, list) or not (owners.taken.get(path) or any(tag and not _nobody(tag) for tag in tags)):
        return False  # no piece changed a line of it: it is as it was only where it is so whole
    texts = _states(project, where, was, now)
    if texts is None or len(tags) != len(texts[1]):
        return False
    before, after = texts
    for kind, i1, i2, j1, j2 in _steps(before, after):
        if kind == "equal":
            continue
        there = [cut for cut in owners.taken.get(path, ()) if cut.first <= j2 and cut.last >= j1]
        taken = collections.Counter(line for cut in there for line in _cut(project, where, path, cut))
        if collections.Counter(before[i1:i2]) - taken or any(tag is None or _nobody(tag) for tag in tags[j1:j2]):
            return False
    return True


def nothing_new(project: Path, where: Path, before: Optional[str], was: Optional[str], now: Optional[str]) -> bool:
    """Whether a file at `now` differs from `before` by no line put in or gone that `was` did not differ by already,
    each its mode and object, None for a file not there: what changed between the two only put lines back."""
    texts = _states(project, where, before, was, now)
    if texts is None:
        return False

    def differs(text) -> collections.Counter:
        found: collections.Counter = collections.Counter()
        for kind, i1, i2, j1, j2 in _steps(texts[0], text):
            if kind != "equal":
                found.update([*(("-", line) for line in texts[0][i1:i2]), *(("+", line) for line in text[j1:j2])])
        return found

    return not differs(texts[2]) - differs(texts[1])


def _states(project: Path, where: Path, *stood: Optional[str]) -> Optional[list]:
    """A file's lines at each of its states, given as its mode and object, none where it was not there; None where its
    mode is not one and the same, or one of them cannot be read as text."""
    texts = [work.lines_of(project, where, at.partition(":")[2]) if at else [] for at in stood]
    modes = {at.partition(":")[0] for at in stood if at}
    return texts if len(modes) <= 1 and all(isinstance(text, list) for text in texts) else None


_AT: dict = {}


def owners_at(project: Path, where: Path, tree: str) -> Optional[Owners]:
    """The owner of each line at a snapshot: as the chain's newest turn's end kept them, followed to `tree`, each line
    changed since then UNSAID; None where no turn's end kept any."""
    held = work.chain(project, where)
    for snap in reversed(held.snaps):
        if snap.kind == "turn" and snap.owners is not None:
            key = (str(where), snap.commit, tree)
            if key not in _AT:
                kept = _read(snap)
                _AT[key] = kept if snap.tree == tree else _follow(project, where, kept, snap.tree, tree, UNSAID)
            return _AT[key]
    return None


def stands(project: Path, where: Path, held: work.Chain, now: str, pieced: dict) -> dict:
    """By (place, claim id), each of the pieces of `of` as the work at the snapshot `now` has it: its footprint, its
    address and its last done."""
    found = {}
    for (place, cid), each in sorted(pieced.items()):
        prints = footprint(project, where, held, cid)
        found[(place, cid)] = prints, address_now(project, where, held, now, place, each, prints), last_done(held, cid)
    return found


def last_done(held: work.Chain, cid: str) -> Optional[tuple[int, Optional[str]]]:
    """The last turn of the chain that declared the piece done, or at whose end it was taken as done again where done
    ones changed it (`renewed`), which keeps its address alone; by its index, with that address. None where no turn
    did."""
    for n in range(len(held.snaps) - 1, -1, -1):
        address = dict(held.snaps[n].addresses).get(cid)
        if address is not None or cid in held.snaps[n].done:
            return n, address
    return None


def checked_at(place: str, hold: dict, *at: str) -> str:
    """The key a command's result is kept by: the digest of its tick and of where it ran, a piece's address, or the
    addresses of the pieces a contract joins."""
    return claims.digest("checked", claims.hold_tick(place, hold), *at)


def kept(held: work.Chain) -> set:
    """Each command of a piece that held at a piece's address, by the digest of its tick and that address, as the
    chain keeps the results of the turns that declared pieces done."""
    return {key for snap in held.snaps for key, result in snap.checked if result == "held"}


def judged(
    tree: claims.Tree,
    addresses: dict,
    checks: list[tuple],
    sets: Optional[dict] = None,
    later: frozenset = frozenset(),
    stood: frozenset = frozenset(),
) -> tuple[dict, dict]:
    """Of the pieces declared done in this turn, by `addresses`, those to judge now, each by (place, claim id) with
    its address: every command of it held, or held before and is put off to its plan's end, as those of `stood` by their
    ticks. And each other one, with the line that says it is not judged, but for one whose commands held as far as they
    ran while another is among `later`, by its tick: its check is still to come."""
    results = {**dict.fromkeys(stood, "held"), **{check[4]: check[2] for check in checks}}
    judge, lines, built = {}, {}, {}
    for (place, cid), each in sorted(unfinished(tree, sets).items()):
        if cid not in addresses or closed(tree, place, each, built):  # closed: read no more
            continue
        ticks = [claims.hold_tick(place, hold) for hold in each["holds"]]
        if all(results.get(key) == "held" for key in ticks):
            judge[(place, cid)] = addresses[cid]
        elif any(results.get(key) != "held" for key in ticks if key not in later):
            lines[(place, cid)] = words.piece_unjudged(each["words"])
    return judge, lines


def mended(project: Path, where: Path, tree: claims.Tree, held: work.Chain, now: str, done: set, sets=None) -> dict:
    """Each piece done before, not in `done`, whose work stands where that done left it and that holds a command never
    run there, by claim id with that address: a command mended since, run at this turn's end with no done declared
    again, so the person's one press is all a mended check takes."""
    ran = {key for snap in held.snaps for key, _ in snap.checked}
    found = {}
    for (place, cid), each in sorted(unfinished(tree, sets).items()):
        last = last_done(held, cid) if cid not in done else None
        if last is None or last[1] is None or all(checked_at(place, hold, last[1]) in ran for hold in each["holds"]):
            continue
        if address_now(project, where, held, now, place, each, footprint(project, where, held, cid)) == last[1]:
            found[cid] = last[1]
    return found


def gave_way(held: work.Chain) -> tuple:
    """Each command that gave way to the person at the last turn's end, as (its tick, the addresses to run it at)."""
    return next((snap.later for snap in reversed(held.snaps) if snap.kind == "turn"), ())


def resumed(
    project: Path,
    where: Path,
    tree: claims.Tree,
    held: work.Chain,
    now: str,
    owners: Optional[Owners],
    finished,
    sets: Optional[dict] = None,
) -> dict:
    """Each piece a command of which gave way at the last turn's end, by claim id with its last done's address, where
    its work still stands there: that command runs at this one. A piece done again now, or that moved since, has its
    commands run by its own done."""
    waits, found = {address for _, at in gave_way(held) for address in at}, {}
    for (place, cid), each in sorted(unfinished(tree, sets).items()) if waits else ():
        done = last_done(held, cid)
        if done is None or done[1] not in waits or (place, cid) in finished:
            continue
        prints = footprint(project, where, held, cid)
        if address_now(project, where, held, now, place, each, prints, owners) == done[1]:
            found[cid] = done[1]
    return found


def to_come(tree: claims.Tree, held: work.Chain) -> set:
    """The rows of each piece whose check is still to come, as a command of it gave way, by (place, row id).
    One that ran in that very turn, and runs once more as its plan ended meanwhile, counts as it held there."""
    ran = {key for key, _ in next((snap.checked for snap in reversed(held.snaps) if snap.kind == "turn"), ())}
    waits = {at for key, there in gave_way(held) if claims.digest("checked", key, *there) not in ran for at in there}
    return {
        (place, claims.row_id(place, row))
        for (place, cid), each in (unfinished(tree).items() if waits else ())
        if (last_done(held, cid) or (0, None))[1] in waits
        for row in each["rows"]
    }


def owed(project: Path, where: Path, tree: claims.Tree, held: work.Chain, keys: set) -> dict:
    """Of the rows a turn's end owes a review, those of a piece still as it was done: each such piece by (place,
    claim id) with its address, where its last done's address is its address now and every command of it held
    there. Its rows are judged now, as at that done; one the person closed since is owed nothing."""
    passed, judge, built = kept(held), {}, {}
    for (place, cid), each in sorted(of(tree).items()):
        rows = {(place, claims.row_id(place, claim)) for claim in each["rows"]}
        done = last_done(held, cid)
        if done is None or not rows & set(keys) or closed(tree, place, each, built):
            continue
        now = address_now(project, where, held, held.snaps[-1].tree, place, each, footprint(project, where, held, cid))
        wanted = [checked_at(place, hold, now) for hold in each["holds"]]
        if now == done[1] and all(at in passed for at in wanted):
            judge[(place, cid)] = now
    return judge


def closed(tree: claims.Tree, place: str, each: dict, built: Optional[dict] = None) -> bool:
    """Whether the person closed a piece of `of`, as its own row, or every task it serves (`recoil.spent`). `built`
    keeps each frame's reach and tasks once for a caller that asks of many pieces."""
    row = each["rows"][0] if each["rows"] else None
    if row is None:
        return False
    if row["state"] == "rest":
        return True
    frame, built = tree.frames[place], {} if built is None else built
    if place not in built:
        built[place] = (ledger.reach(frame), recoil.tasks(frame))
    return recoil.spent(frame, row, *built[place])


def moved(project: Path, where: Path, tree: claims.Tree, held: work.Chain, changed: list[str]) -> tuple:
    """What a turn's end tells of its pieces, the chain holding the turn as its last snapshot: each piece done before
    this turn whose files this change touched and whose address moved, open again, with those files; and each set of
    files this change touched that two pieces or more hold whole (`_whole`), with those pieces' words."""
    found, touched = unfinished(tree), set(changed)
    if not found or not touched or not held.snaps:
        return [], []
    now, last = held.snaps[-1].tree, len(held.snaps) - 1
    prints = {key: footprint(project, where, held, key[1]) for key in found}
    owners = owners_at(project, where, now)
    whole = {key: _whole(owners, key[1], paths) for key, paths in prints.items()}
    lines, built = [], {}
    for (place, cid), piece in sorted(found.items()):
        done, hit = last_done(held, cid), sorted(set(prints[(place, cid)]) & touched)
        if done is None or done[0] == last or not hit or closed(tree, place, piece, built):  # closed: opens no more
            continue
        if address_now(project, where, held, now, place, piece, prints[(place, cid)]) != done[1]:
            lines.append((piece["words"], hit))
    shared: dict = {}
    for path in sorted(touched):  # a file two pieces or more hold whole, where any change opens each of them
        holders = tuple(sorted(piece["words"] for key, piece in found.items() if path in whole[key]))
        if len(holders) > 1:
            shared.setdefault(holders, []).append(path)
    return lines, [(list(owners), paths) for owners, paths in sorted(shared.items())]


def replaced(held: work.Chain, changed: list[str], passed: set) -> tuple[list[str], list[str]]:
    """Of the files this turn's change touched, each held whole that it passed from a piece to another piece's window,
    where a piece of `passed` other than that window held it before; and those pieces, by claim id. The chain holds the
    turn as its last snapshot. Each such piece keeps the object it left (`_passed`), so none opens, and none is read
    again."""
    if not held.snaps or held.snaps[-1].kind != "turn" or held.snaps[-1].owners is None:
        return [], []
    now = dict(held.snaps[-1].owners)
    _, before = _kept_owners(held, len(held.snaps) - 1)
    files, pieces = [], set()
    for path in sorted(set(changed)):
        old, new = before.get(path), now.get(path)
        if not (isinstance(old, work.Whole) and isinstance(new, work.Whole) and owned(new) and new.by != old.by):
            continue
        holders = {cid for cid, _ in old.left if cid in passed and cid != new.by}
        if holders:
            files.append(path)
            pieces |= holders
    return files, sorted(pieces)


def numbered(tree: claims.Tree) -> tuple[list, dict]:
    """In a root of pieces, the person's own rows as the picker numbers them, as (number, whether an extra, words):
    each row above the pieces, then each piece that rests on none of them, an extra they kept; and by each other
    piece's words, the numbers of the rows above it keeps open. Nothing where the root is no frame of pieces."""
    frame = tree.frames.get("")
    if frame is None:
        return [], {}
    taken = frame["claims"]
    above = [claim for claim in taken if claim["owner"] == "parts" and claim["narrows"] is None]
    at: dict = {}
    for n, claim in enumerate(above, 1):
        at.setdefault((claim.get("ledger") or {}).get("id"), []).append(n)
    rests: dict = {n: set() for n in range(1, len(above) + 1)}
    for claim in taken:
        if claim["narrows"] is not None or claim["owner"] != "work":
            continue
        for ref in (claim.get("ledger") or {}).get("rests") or []:
            for n in at.get(ref.get("id"), ()):
                rests[n].add(claim["words"])
    order = [claim["words"] for claim in taken]
    first: dict = {}
    for i, said in enumerate(order):
        first.setdefault(said, i)

    def place(each: dict) -> int:
        try:
            return first[each["words"]]
        except KeyError:
            return order.index(each["words"])

    pieces = sorted(of(tree).values(), key=place)
    open_: dict = {said: [] for said in dict.fromkeys(each["words"] for each in pieces)}
    for n in range(1, len(above) + 1):
        for said in rests[n]:  # each a piece of the root, so a key of open_ already
            open_.setdefault(said, []).append(n)
    keeps = {said: numbers for said, numbers in open_.items() if numbers}
    # a risk they took that no row of theirs needs is no work of the plan, and so no extra
    risks = {claim["words"] for claim in taken if claim["narrows"] is None and claim.get("ground") == words.RISK_TAKEN}
    extras = [each["words"] for each in pieces if not open_[each["words"]] and each["words"] not in risks]
    return [
        *((n, False, claim["words"]) for n, claim in enumerate(above, 1)),
        *((n, True, said) for n, said in enumerate(extras, len(above) + 1)),
    ], {said: numbers for said, numbers in keeps.items() if numbers}
