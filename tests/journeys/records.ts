// Made by tests/journey.py from the real hooks and command line: `python3 tests/journey.py --write`.
// Never edited by hand; tests/test_journeys.py holds it to what the code makes now.
export const JOURNEYS: Record<string, any> = {
 "a-command-failed": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 1, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [\"frame-loop: check «The list tests pass.» · failed at its last run\"], \"tasks\": [\"  ✗ failed  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":1,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[\"frame-loop: check «The list tests pass.» · failed at its last run\"],\"tasks\":[\"  ✗ failed  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n      ! not read  The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n      · not done  Notes leave as files.\n  ✗ failed    The list tests pass. · exit 1\nClaude goes on with these."
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n      ! not read  The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n      · not done  Notes leave as files.\n  ✗ failed    The list tests pass. · exit 1\nClaude goes on with these."
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": "frame-loop · 1 command or rule failed"
     }
    ],
    "sent back": [
     "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n      ! not read  The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n      · not done  Notes leave as files.\n  ✗ failed    The list tests pass. · exit 1\nClaude goes on with these."
    ],
    "step": {
     "kind": "the session",
     "text": "declares the first piece done"
    }
   }
  ],
  "pending": false
 },
 "a-first-plan": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop: check on"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes are listed in the order they came."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "laid": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 1, \"tasks\": 1, \"calls\": 24}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list prints the notes oldest first."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list prints the notes oldest first."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      }
     ],
     "laid": "d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8",
     "order": [
      {
       "carries": [
        "IM1",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      }
     ],
     "reason": null,
     "title": "Notes in order"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n   1: Decide  ❯ 2: Work 1    3: Checks 1\n I'd build                                                              │ Check\n ───────────────────────────────────────────────────────────────────────┼───────\n   1  Notes are listed in the order they came.                          │\n        The list keeps the order notes came in.                         │\n About 24 reader calls.\n ❯ OK, build it\n o: build · enter build · 1–3 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1  Notes are listed in the order they came."
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 1 task in shop"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 24, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":24,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 10 model calls\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ held    commands 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ held    commands 1 of 1"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "step": {
     "kind": "the session",
     "text": "changes the list and declares its piece done"
    }
   }
  ],
  "pending": false
 },
 "a-plan-finished": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop: check on"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes are listed in the order they came."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "laid": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 1, \"tasks\": 1, \"calls\": 24}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list prints the notes oldest first."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list prints the notes oldest first."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      }
     ],
     "laid": "d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8",
     "order": [
      {
       "carries": [
        "IM1",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      }
     ],
     "reason": null,
     "title": "Notes in order"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1  Notes are listed in the order they came."
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 1 task in shop"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 24, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":24,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 10 model calls\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ held    commands 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ held    commands 1 of 1"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "step": {
     "kind": "the session",
     "text": "changes the list and declares its piece done"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes can be searched."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes can be searched.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes can be searched.",
     "laid": null,
     "title": "Search the notes"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the search request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"2\", \"path\": \"/made-up/machine/proposals/2.json\", \"faults\": [], \"said\": \"frame-loop · proposal 2: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Search the notes\", \"items\": [{\"words\": \"Notes can be searched.\", \"of\": \"Notes can be searched.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps a search of the notes.\", \"of\": \"Notes can be searched.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes a search finds.\"], \"reversal\": {\"words\": \"It is not so that The list keeps a search of the notes.\", \"lines\": [\"It is not so that The list prints the notes a search finds.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The list prints the notes a search finds.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes a search finds.\"}}]}}], \"holds\": [{\"words\": \"The search tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps a search of the notes.\", \"ledger\": {\"id\": \"EV2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM2\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes can be searched.\", \"laid\": \"886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205\", \"items\": [{\"id\": \"UP2\", \"words\": \"Notes can be searched.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM2\", \"words\": \"The list prints the notes a search finds.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes a search finds.\"}, \"opening\": false}, {\"id\": \"EV2\", \"words\": \"The search tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM2\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps a search of the notes.\", \"carries\": [\"IM2\", \"EV2\"]}]}, \"id\": \"2\"}, \"shown\": \"624bef7431225745d590f7121725a3ac6cd0459fa753704e77a7c776d9a4bd30\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 1, \"tasks\": 1, \"calls\": 24}}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "2"
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "2"
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes can be searched.",
     "items": [
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be searched."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list prints the notes a search finds."
       },
       "id": "IM2",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list prints the notes a search finds."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV2",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The search tests pass."
      }
     ],
     "laid": "886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205",
     "order": [
      {
       "carries": [
        "IM2",
        "EV2"
       ],
       "words": "The list keeps a search of the notes."
      }
     ],
     "reason": null,
     "title": "Search the notes"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}",
     "/made-up/machine/proposals/2.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Search the notes\",\n \"items\": [\n  {\n   \"words\": \"Notes can be searched.\",\n   \"of\": \"Notes can be searched.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps a search of the notes.\",\n   \"of\": \"Notes can be searched.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list prints the notes a search finds.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps a search of the notes.\",\n     \"lines\": [\n      \"It is not so that The list prints the notes a search finds.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM2\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The list prints the notes a search finds.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes a search finds.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The search tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps a search of the notes.\",\n   \"ledger\": {\n    \"id\": \"EV2\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM2\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes can be searched.\",\n  \"laid\": \"886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205\",\n  \"items\": [\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be searched.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM2\",\n    \"words\": \"The list prints the notes a search finds.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes a search finds.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV2\",\n    \"words\": \"The search tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps a search of the notes.\",\n    \"carries\": [\n     \"IM2\",\n     \"EV2\"\n    ]\n   }\n  ]\n },\n \"id\": \"2\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "proposes the search plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\", \"/made-up/shop/.frame/retired/c2fd4fa5df12c15b.json\"], \"approved\": 3, \"retired\": \"1 finished plan retired\", \"said\": \"I approved the plan: 1 task, 1 command and 1 finished plan retired.\\n  1  Notes can be searched.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"01d30798c9d8b0cb996dd64a916a63f163a42618d3582b368aac4134732f9d6d\\\",\\n  \\\"0ca97735c074ef4c6f56182475b11781f67407470bab55c121b4cb706617f0e5\\\",\\n  \\\"593649ed58da4b32d73ff06014b546f7dabb68464e01607261679cd7098a037b\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes can be searched.\\\",\\n    \\\"The list keeps a search of the notes.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The search tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps a search of the notes.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV2\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM2\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"624bef7431225745\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "2",
       "--ticked",
       "0,1",
       "--shown",
       "624bef7431225745d590f7121725a3ac6cd0459fa753704e77a7c776d9a4bd30"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task, 1 command and 1 finished plan retired.\n  1  Notes can be searched."
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 1 task in shop · 1 finished plan retired"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"01d30798c9d8b0cb996dd64a916a63f163a42618d3582b368aac4134732f9d6d\\\",\\n  \\\"0ca97735c074ef4c6f56182475b11781f67407470bab55c121b4cb706617f0e5\\\",\\n  \\\"593649ed58da4b32d73ff06014b546f7dabb68464e01607261679cd7098a037b\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes can be searched.\\\",\\n    \\\"The list keeps a search of the notes.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The search tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps a search of the notes.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV2\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM2\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"624bef7431225745\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"01d30798c9d8b0cb996dd64a916a63f163a42618d3582b368aac4134732f9d6d\\\",\\n  \\\"0ca97735c074ef4c6f56182475b11781f67407470bab55c121b4cb706617f0e5\\\",\\n  \\\"593649ed58da4b32d73ff06014b546f7dabb68464e01607261679cd7098a037b\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes can be searched.\\\",\\n    \\\"The list keeps a search of the notes.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The search tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps a search of the notes.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV2\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM2\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"624bef7431225745\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"20 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 1 the change touches, 1 passed · the check took 0 s for 10 model calls\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"20 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 24, \"spent\": \"\"}, \"spent\": \"10 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":24,\"spent\":\"\"},\"spent\":\"10 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 10 model calls\n  ✓ passed  1  Notes can be searched.\n  ✓ held    commands 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed  1  Notes can be searched.\n  ✓ held    commands 1 of 1"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "step": {
     "kind": "the session",
     "text": "changes the search and declares its piece done"
    }
   }
  ],
  "pending": false
 },
 "a-reader-in-doubt": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"28 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 3, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"28 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":3,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 84, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":84,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 2 tasks passed · 0 s · 28 model calls\n  ✓ passed    1  Notes are listed in the order they came.\n  · open      2  Notes can be exported.\n      ? not sure  The export writes one file per note.\n      · not seen  An export keeps a file that is already there.\n  ✓ held      commands 1 of 1\nClaude goes on with these."
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 2 tasks passed · {time} · {spent}\n  ✓ passed    1  Notes are listed in the order they came.\n  · open      2  Notes can be exported.\n      ? not sure  The export writes one file per note.\n      · not seen  An export keeps a file that is already there.\n  ✓ held      commands 1 of 1\nClaude goes on with these."
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "sent back": [
     "frame-loop · 1 of 2 tasks passed · 0 s · 28 model calls\n  ✓ passed    1  Notes are listed in the order they came.\n  · open      2  Notes can be exported.\n      ? not sure  The export writes one file per note.\n      · not seen  An export keeps a file that is already there.\n  ✓ held      commands 1 of 1\nClaude goes on with these."
    ],
    "step": {
     "kind": "the session",
     "text": "declares both pieces done, with the check on"
    }
   }
  ],
  "pending": false
 },
 "a-task-in-its-own-words": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"32 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  ✗ failed  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"32 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  ✗ failed  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 84, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":84,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 2 tasks passed · 0 s · 32 model calls\n  ✗ failed  1  Notes are listed in the order they came.\n  ✓ passed  2  Notes can be exported.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 2 tasks passed · {time} · {spent}\n  ✗ failed  1  Notes are listed in the order they came.\n  ✓ passed  2  Notes can be exported.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "sent back": [
     "frame-loop · 1 of 2 tasks passed · 0 s · 32 model calls\n  ✗ failed  1  Notes are listed in the order they came.\n  ✓ passed  2  Notes can be exported.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
    ],
    "step": {
     "kind": "the session",
     "text": "declares both pieces done, with the check on"
    }
   }
  ],
  "pending": false
 },
 "some-passed": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"28 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 4, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  ✗ failed  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"28 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":4,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  ✗ failed  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 84, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":84,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 2 tasks passed · 0 s · 28 model calls\n  ✓ passed  1  Notes are listed in the order they came.\n  ✗ failed  2  Notes can be exported.\n      ✗ failed  The export writes one file per note.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 2 tasks passed · {time} · {spent}\n  ✓ passed  1  Notes are listed in the order they came.\n  ✗ failed  2  Notes can be exported.\n      ✗ failed  The export writes one file per note.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "sent back": [
     "frame-loop · 1 of 2 tasks passed · 0 s · 28 model calls\n  ✓ passed  1  Notes are listed in the order they came.\n  ✗ failed  2  Notes can be exported.\n      ✗ failed  The export writes one file per note.\n  ✓ held    commands 1 of 1\nClaude goes on with these."
    ],
    "step": {
     "kind": "the session",
     "text": "declares both pieces done, with the check on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 1, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"28 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 4, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  ✗ failed  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":1,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"28 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":4,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  ✗ failed  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "nothing",
      "text": "nothing new"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "step": {
     "kind": "you type",
     "text": "thanks, later"
    }
   }
  ],
  "pending": false
 },
 "the-check-was-off": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"off\", \"said\": \"frame-loop: check off · commands still run\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"off\\n\"}}\n"
      },
      "args": [
       "off"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop: check off · commands still run"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "/frame-loop off"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"off\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"off\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 2, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  – skipped  1  Notes are listed in the order they came. · check off\", \"  – skipped  2  Notes can be exported. · check off\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":2,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  – skipped  1  Notes are listed in the order they came. · check off\",\"  – skipped  2  Notes can be exported. · check off\"],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": \"frame-loop: switch · set before Claude's Bash call · from next prompt\", \"now\": {\"said\": \"running 1 command\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":\"frame-loop: switch · set before Claude's Bash call · from next prompt\",\"now\":{\"said\":\"running 1 command\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 tasks open · check off\n  – skipped   1  Notes are listed in the order they came. · check off\n      ! not read  The list keeps the order notes came in.\n  – skipped   2  Notes can be exported. · check off\n      ! not read  Notes leave as files.\n  ✓ held      commands 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running 1 command · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 tasks open · check off\n  – skipped   1  Notes are listed in the order they came. · check off\n      ! not read  The list keeps the order notes came in.\n  – skipped   2  Notes can be exported. · check off\n      ! not read  Notes leave as files.\n  ✓ held      commands 1 of 1"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": "frame-loop · check off"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "declares both pieces done"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on · next turn's end reads about 84 reader calls\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · next turn's end\", \"  · open  2  Notes can be exported. · next turn's end\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · next turn's end\",\"  · open  2  Notes can be exported. · next turn's end\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop: check on · next turn's end reads about {calls} reader calls"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed · the check took 0 s for 32 model calls\", \"tension\": {\"open\": 0, \"fulfilled\": 2, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"32 model calls\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed · the check took 0 s for 32 model calls\",\"tension\":{\"open\":0,\"fulfilled\":2,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"32 model calls\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[],\"check\":null,\"waits\":false}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"writer\": 0, \"records\": 0, \"tokens\": null, \"about\": 84, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · 1 held · of 2 the change touches, 2 open · 2 of them not read, check off\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"writer\":0,\"records\":0,\"tokens\":null,\"about\":84,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 of 2 tasks passed · 0 s · 32 model calls\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ passed  2  Notes can be exported.\n  ✓ held    commands 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 of 2 tasks passed · {time} · {spent}\n  ✓ passed  1  Notes are listed in the order they came.\n  ✓ passed  2  Notes can be exported.\n  ✓ held    commands 1 of 1"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "step": {
     "kind": "you type",
     "text": "ok"
    }
   }
  ],
  "pending": false
 },
 "the-groups": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes are listed in the order they came."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "laid": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"Order means the time a note was added.\", \"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that Order means the time a note was added.\", \"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"QU1\", \"layer\": \"user_posture\", \"role\": \"interpretation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"Order means the time a note was added.\", \"check\": {\"how\": \"person\", \"words\": \"You said order; I take it as the time added. OK?\"}, \"ask\": \"You said order; I take it as the time added. OK?\"}, {\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"QU1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}, {\"id\": \"UN1\", \"layer\": \"uncertainty\", \"role\": \"unknown\", \"provenance\": \"unverified\", \"status\": \"unknown\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"words\": \"Notes saved before this keep the order they had.\", \"check\": null, \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"evidence\", \"role\": \"evidence\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [{\"kind\": \"lines\", \"path\": \"notes.py\", \"from\": 1, \"to\": 1}]}], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"QU1\", \"words\": \"Order means the time a note was added.\", \"layer\": \"user_posture\", \"role\": \"interpretation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"person\", \"words\": \"You said order; I take it as the time added. OK?\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"evidence\", \"role\": \"evidence\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [{\"kind\": \"lines\", \"path\": \"notes.py\", \"from\": 1, \"to\": 1}], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"QU1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"UN1\", \"words\": \"Notes saved before this keep the order they had.\", \"layer\": \"uncertainty\", \"role\": \"unknown\", \"provenance\": \"unverified\", \"status\": \"unknown\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"QU1\", \"IM1\", \"EV1\", \"UN1\"]}]}, \"id\": \"1\"}, \"shown\": \"67b02e4ff2aeab9d98d9d95cfdfb8bc1e2615902668b305391b786c3d61a5505\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 2, \"tasks\": 1, \"calls\": 36}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "person",
        "words": "You said order; I take it as the time added. OK?"
       },
       "id": "QU1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "interpretation",
       "status": "proposed",
       "words": "Order means the time a note was added."
      },
      {
       "check": null,
       "id": "FD1",
       "layer": "evidence",
       "opening": false,
       "provenance": "source_supported",
       "rests": [
        {
         "from": 1,
         "kind": "lines",
         "path": "notes.py",
         "to": 1
        }
       ],
       "role": "evidence",
       "status": "observed",
       "words": "The list is built in notes.py."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list prints the notes oldest first."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "QU1",
         "kind": "item"
        },
        {
         "id": "FD1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list prints the notes oldest first."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": null,
       "id": "UN1",
       "layer": "uncertainty",
       "opening": false,
       "provenance": "unverified",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "unknown",
       "status": "unknown",
       "words": "Notes saved before this keep the order they had."
      }
     ],
     "laid": "d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8",
     "order": [
      {
       "carries": [
        "QU1",
        "IM1",
        "EV1",
        "UN1"
       ],
       "words": "The list keeps the order notes came in."
      }
     ],
     "reason": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n ❯ 1: Decide 2    2: Work 1    3: Found 1    4: Checks 1\n To answer\n ❯ 1a  You said order; I take it as the time added. OK?                 │ Review\n You take on by approving\n   1b  Risk: Notes saved before this keep the order they had. OK?       │ Review\n About 36 reader calls.\n   OK, build it\n y: yes · n: no · enter change · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "you press",
     "text": "y"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n ❯ 1: Decide    2: Work 1    3: Found 1    4: Checks 1\n To answer\n   1a  You said order; I take it as the time added. OK?                 │ Yes\n You take on by approving\n   1b  Risk: Notes saved before this keep the order they had. OK?       │ Yes\n About 36 reader calls.\n ❯ OK, build it\n o: build · enter build · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "y"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n ❯ 1: Decide    2: Work 1    3: Found 1    4: Checks 1\n To answer\n   1a  You said order; I take it as the time added. OK?                 │ Yes\n You take on by approving\n   1b  Risk: Notes saved before this keep the order they had. OK?       │ Yes\n About 36 reader calls.\n ❯ OK, build it\n ↑ ↓, tab, shift+tab  move between the rows of the group shown, and OK, build it\n in Decide, round again at either end\n pgup pgdn  move a page up or down the list\n a digit  show the tab of that number, as the bar counts the tabs that hold\n anything\n y  yes: answers the row under the cursor and goes to the next under review\n n  no: marks the row under the cursor no; OK then sends the rows marked no back\n as your change, and builds nothing\n enter  open a line under the row; enter in the empty line confirms a row under\n review, words send your change, and on OK it builds it\n o  build it, once nothing is left to review\n d  the details of the row: its pieces, their parts and their checks\n h  this list; h again closes it\n esc  close this list, or the picker for now, nothing approved; /frame-loop\n reopens the picker as you left it\n h: close it · esc close it"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "h"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "you press",
     "text": "h"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n   1: Decide    2: Work 1  ❯ 3: Found 1    4: Checks 1\n ❯ The list is built in notes.py.                                       notes.py\n About 36 reader calls.\n   OK, build it\n o: build · enter change · d: details · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "3"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n   1: Decide    2: Work 1    3: Found 1  ❯ 4: Checks 1\n ❯ The list tests pass.\n About 36 reader calls.\n   OK, build it\n n: no · o: build · enter change · d: details · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "4"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"Nothing here can settle this, so it is closed by you, as a risk you take. OK?\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n   1: Decide  ❯ 2: Work 1    3: Found 1    4: Checks 1\n I'd build                                                              │ Check\n ───────────────────────────────────────────────────────────────────────┼───────\n ❯ 1  Notes are listed in the order they came.                          │\n        The list keeps the order notes came in.                         │\n About 36 reader calls.\n   OK, build it\n n: no · o: build · enter change · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "2"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"029cd7ff355a1e08e114fe8d552fe398e7f9cb224d8e1fc8879a692b0e3da43c\\\",\\n  \\\"054b61994bf4d792cbba4a3cc24d1348c0f3ae9bb352f45dd4c86de105ec2ced\\\",\\n  \\\"30af0c08148ac12870d85b1cc801c1b727fc9a50c8636a1c9cd437dd0bf6c404\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"67b02e4ff2aeab9d\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "67b02e4ff2aeab9d98d9d95cfdfb8bc1e2615902668b305391b786c3d61a5505"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"029cd7ff355a1e08e114fe8d552fe398e7f9cb224d8e1fc8879a692b0e3da43c\\\",\\n  \\\"054b61994bf4d792cbba4a3cc24d1348c0f3ae9bb352f45dd4c86de105ec2ced\\\",\\n  \\\"30af0c08148ac12870d85b1cc801c1b727fc9a50c8636a1c9cd437dd0bf6c404\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"67b02e4ff2aeab9d\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"029cd7ff355a1e08e114fe8d552fe398e7f9cb224d8e1fc8879a692b0e3da43c\\\",\\n  \\\"054b61994bf4d792cbba4a3cc24d1348c0f3ae9bb352f45dd4c86de105ec2ced\\\",\\n  \\\"30af0c08148ac12870d85b1cc801c1b727fc9a50c8636a1c9cd437dd0bf6c404\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"67b02e4ff2aeab9d\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 2, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":2,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1  Notes are listed in the order they came.\nI said yes to:\n  1a  You said order; I take it as the time added.\n  1b  A risk you take: Notes saved before this keep the order they had."
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 1 task in shop"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   }
  ],
  "pending": false
 },
 "work-not-declared": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "Notes are listed in the order they came, and notes can be exported."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "laid": null,
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 5, \"tasks\": 2, \"calls\": 84}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came, and notes can be exported.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes can be exported."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM11",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "A new note appears last in the list."
       },
       "id": "IM12",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "A new note appears last in the list."
      },
      {
       "check": {
        "how": "seen",
        "words": "README.md tells that the list keeps the order notes came in."
       },
       "id": "IM13",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The README says the list keeps the order notes came in."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM11",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": {
        "how": "seen",
        "words": "The export writes one file per note."
       },
       "id": "IM21",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The export writes one file per note."
      },
      {
       "check": {
        "how": "seen",
        "words": "An export keeps a file that is already there."
       },
       "id": "IM22",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "An export keeps a file that is already there."
      }
     ],
     "laid": "9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82",
     "order": [
      {
       "carries": [
        "IM11",
        "IM12",
        "IM13",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM21",
        "IM22"
       ],
       "words": "Notes leave as files."
      }
     ],
     "reason": null,
     "title": "Notes in order, and exported"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, and exported\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Notes can be exported.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\",\n     \"A new note appears last in the list.\",\n     \"The README says the list keeps the order notes came in.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\",\n      \"It is not so that A new note appears last in the list.\",\n      \"It is not so that The README says the list keeps the order notes came in.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM11\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     },\n     {\n      \"id\": \"IM12\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"A new note appears last in the list.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"A new note appears last in the list.\"\n      }\n     },\n     {\n      \"id\": \"IM13\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The README says the list keeps the order notes came in.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"README.md tells that the list keeps the order notes came in.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Notes leave as files.\",\n   \"of\": \"Notes can be exported.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The export writes one file per note.\",\n     \"An export keeps a file that is already there.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Notes leave as files.\",\n     \"lines\": [\n      \"It is not so that The export writes one file per note.\",\n      \"It is not so that An export keeps a file that is already there.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM21\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"The export writes one file per note.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The export writes one file per note.\"\n      }\n     },\n     {\n      \"id\": \"IM22\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"An export keeps a file that is already there.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"An export keeps a file that is already there.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came, and notes can be exported.\",\n  \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Notes can be exported.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM11\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM12\",\n    \"words\": \"A new note appears last in the list.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"A new note appears last in the list.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM13\",\n    \"words\": \"The README says the list keeps the order notes came in.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"README.md tells that the list keeps the order notes came in.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM11\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM21\",\n    \"words\": \"The export writes one file per note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The export writes one file per note.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM22\",\n    \"words\": \"An export keeps a file that is already there.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"An export keeps a file that is already there.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM11\",\n     \"IM12\",\n     \"IM13\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Notes leave as files.\",\n    \"carries\": [\n     \"IM21\",\n     \"IM22\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "the session",
     "setup": true,
     "text": "proposes its plan"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you press",
     "setup": true,
     "text": "o"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: the work changed in the root · of 2 the change touches, 2 open · 2 of them not done\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 1}, \"alert\": \"frame-loop · 1 file’s changes weren’t linked to a task\", \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: the work changed in the root · of 2 the change touches, 2 open · 2 of them not done\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":1},\"alert\":\"frame-loop · 1 file’s changes weren’t linked to a task\",\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 tasks open\n  1 file’s changes weren’t linked to a task"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 tasks open\n  1 file’s changes weren’t linked to a task"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": "frame-loop · 1 file’s changes weren’t linked to a task"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "changes the list and declares nothing"
    }
   }
  ],
  "pending": false
 },
 "your-words-a-task": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes are listed in the order they came. Nothing is ever deleted."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came. Nothing is ever deleted.",
     "laid": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Nothing is ever deleted.\", \"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 1, \"tasks\": 1, \"calls\": 24}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came. Nothing is ever deleted.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        },
        {
         "id": "FD1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": null,
       "id": "FD1",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The list is built in notes.py."
      },
      {
       "check": null,
       "id": "FD2",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "Notes are kept in notes.json."
      },
      {
       "check": null,
       "id": "FD3",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The README tells how to add a note."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "consequence",
       "status": "established",
       "words": "Nothing is ever deleted."
      }
     ],
     "laid": "0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe",
     "order": [
      {
       "carries": [
        "IM1",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      }
     ],
     "reason": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n ❯ 1: Decide 1    2: Work 1    3: Found 4    4: Checks 1\n To answer\n ❯ Your words: Nothing is ever deleted.                                 │ Review\n     ↳ No task is made of them. Leave them out?                         │\n About {calls} reader calls.\n   OK, build it\n y: yes · n: no · enter change · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "proposes a plan that makes no task of the second sentence"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "you press",
     "text": "enter"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · your change went to Claude · the plan comes back after its answer"
     },
     {
      "kind": "the session",
      "owner": "told",
      "text": "is told the change once, about the row of the person's words"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "Make it a task."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"2\", \"path\": \"/made-up/machine/proposals/2.json\", \"faults\": [], \"said\": \"frame-loop · proposal 2: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, never deleted\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Nothing is ever deleted.\", \"of\": \"Nothing is ever deleted.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}, {\"words\": \"Delete is refused.\", \"of\": \"Nothing is ever deleted.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"Deleting a note is refused.\"], \"reversal\": {\"words\": \"It is not so that Delete is refused.\", \"lines\": [\"It is not so that Deleting a note is refused.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"Deleting a note is refused.\", \"check\": {\"how\": \"seen\", \"words\": \"Deleting a note is refused.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM2\", \"words\": \"Deleting a note is refused.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"Deleting a note is refused.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}, {\"words\": \"Delete is refused.\", \"carries\": [\"IM2\"]}]}, \"id\": \"2\"}, \"shown\": \"a57cea8be54d11934eaa994ae7034b1cefd33b6b7125bea72d060f6e23b4a737\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 2, \"tasks\": 2, \"calls\": 48}}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "2"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "2"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came. Nothing is ever deleted.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        },
        {
         "id": "FD1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": null,
       "id": "FD1",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The list is built in notes.py."
      },
      {
       "check": null,
       "id": "FD2",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "Notes are kept in notes.json."
      },
      {
       "check": null,
       "id": "FD3",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The README tells how to add a note."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Nothing is ever deleted."
      },
      {
       "check": {
        "how": "seen",
        "words": "Deleting a note is refused."
       },
       "id": "IM2",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP2",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "Deleting a note is refused."
      }
     ],
     "laid": "0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe",
     "order": [
      {
       "carries": [
        "IM1",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      },
      {
       "carries": [
        "IM2"
       ],
       "words": "Delete is refused."
      }
     ],
     "reason": null,
     "title": "Notes in order, never deleted"
    },
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/2.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, never deleted\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"of\": \"Nothing is ever deleted.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Delete is refused.\",\n   \"of\": \"Nothing is ever deleted.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Deleting a note is refused.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Delete is refused.\",\n     \"lines\": [\n      \"It is not so that Deleting a note is refused.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM2\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"Deleting a note is refused.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"Deleting a note is refused.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM2\",\n    \"words\": \"Deleting a note is refused.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"Deleting a note is refused.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Delete is refused.\",\n    \"carries\": [\n     \"IM2\"\n    ]\n   }\n  ]\n },\n \"id\": \"2\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n   1: Decide  ❯ 2: Work 2    3: Found 3    4: Checks 1\n I'd build                                                              │ Check\n ───────────────────────────────────────────────────────────────────────┼───────\n   1  Notes are listed in the order they came.                          │\n        The list keeps the order notes came in.                         │\n   2  Nothing is ever deleted.                                          │\n        Delete is refused.                                              │\n About {calls} reader calls.\n ❯ OK, build it\n o: build · enter build · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "proposes the plan again, with the second sentence as a task"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Nothing is ever deleted.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"073f60244bfe7d9ee6fb50cd067a28349751a6d380cdcea041e5b1aae3da88c9\\\",\\n  \\\"47ac09383d821c6d1e71ef3f16735c1a42844f8dac185bc60547e47e06f6da29\\\",\\n  \\\"5102d4d7128edb0de88e66685faf52cd199c05ebb2e7793971da179352204052\\\",\\n  \\\"5eb6642d43760bce94a6cd5873b5b70338178c2fadfdb03f73a962f6b8a1cfc2\\\",\\n  \\\"9a681fad546a10cc245dc95a75db84916eba4e7a624eac3a63fa4c006d0049d1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Nothing is ever deleted.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Delete is refused.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a57cea8be54d1193\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "2",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "a57cea8be54d11934eaa994ae7034b1cefd33b6b7125bea72d060f6e23b4a737"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"073f60244bfe7d9ee6fb50cd067a28349751a6d380cdcea041e5b1aae3da88c9\\\",\\n  \\\"47ac09383d821c6d1e71ef3f16735c1a42844f8dac185bc60547e47e06f6da29\\\",\\n  \\\"5102d4d7128edb0de88e66685faf52cd199c05ebb2e7793971da179352204052\\\",\\n  \\\"5eb6642d43760bce94a6cd5873b5b70338178c2fadfdb03f73a962f6b8a1cfc2\\\",\\n  \\\"9a681fad546a10cc245dc95a75db84916eba4e7a624eac3a63fa4c006d0049d1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Nothing is ever deleted.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Delete is refused.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a57cea8be54d1193\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"073f60244bfe7d9ee6fb50cd067a28349751a6d380cdcea041e5b1aae3da88c9\\\",\\n  \\\"47ac09383d821c6d1e71ef3f16735c1a42844f8dac185bc60547e47e06f6da29\\\",\\n  \\\"5102d4d7128edb0de88e66685faf52cd199c05ebb2e7793971da179352204052\\\",\\n  \\\"5eb6642d43760bce94a6cd5873b5b70338178c2fadfdb03f73a962f6b8a1cfc2\\\",\\n  \\\"9a681fad546a10cc245dc95a75db84916eba4e7a624eac3a63fa4c006d0049d1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Nothing is ever deleted.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Delete is refused.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a57cea8be54d1193\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 2, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Nothing is ever deleted.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":2,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Nothing is ever deleted.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 2 tasks in shop"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   }
  ],
  "pending": false
 },
 "your-words-left-out": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\", \"rules\": \"A short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"copies\": {\"approved.json\": null, \"switch\": null}, \"digests\": {\"approved.json\": null, \"switch\": null}}\n"
      },
      "args": [],
      "stdin": "",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":null}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": false, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":false,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "start",
     "text": ""
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": null, \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "on"
      ],
      "stdin": null,
      "verb": "switch"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "setup": true,
    "step": {
     "kind": "you type",
     "setup": true,
     "text": "/frame-loop on"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "you type",
     "text": "Notes are listed in the order they came. Nothing is ever deleted."
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"said\": \"Nothing of this call is kept. Answer the prompt above in the next propose call, as its fields ask: the ledger, with a title and, where a mismatch brought it, the reason. frame-loop builds the proposal from it.\\n\\nA short answer is enough. An item may give only its id, words, check and rests, with its kind, task where it names none, work or found. frame-loop fills in the layer, role, provenance and status of that kind, an opening of false, and with no order one step in the title's words. An id another plan holds is renamed.\\n\\nA row's words are what the person reads in the picker. Write them as a good command-line tool speaks: one short plain sentence, at most 80 characters, that says what they get or see. No path, no id, and none of this ledger's own words. The same word for the same thing in every row. A question asks one thing they can answer with yes. A risk says what could go wrong for them. Write each thing they asked for as a task in words of your own, one plain row of what the software then does, as they would want to read it. The check's words are for the reader, and keep the rules below.\\n\\nBefore you send it, hold it to these rules. Its form checks some of them, and the reader of the finished work the rest:\\n- Word each step as one claim its work makes so, in plain words a line of the account could hold, never an activity nor a figure of speech such as «stays green», in words of your own that no item and no other step has: «The list keeps the order notes came in.» beside the declared «Notes are listed in the order they came.», never «Sorting the list».\\n- Word the check of each item checked seen as a line of the account of the finished change would say it: one thing a person using or running the software could then observe, as «The list shows notes in the order they came.», or one thing a page then tells, as «README.md tells how to sort the list.». How the code is built, what a help text, a message or a comment says, what you do while you work and what anything costs are never seen, so check them by a command, ask the person, or leave them out.\\n- A choice still open is a question for the person, never the words of an item.\\n- A declared commitment that says what the software does is read in its words against the account, with no check of its own. A declared commitment that no line of an account could show takes a command as its own check, never one on another item that rests on it, and keeps its words: an account tells no test, comment or layout of a page, so «Every change is checked.», «It comes with a test.» and «It has a heading of its own.» each take one, as the whole suite passing or a search for the heading, and so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it serves staying a promise of its own with its reading. A question would not do, as its answer is read against the account too. Where no command can show it, it stays as declared, for the person to close once its work passes.\\n- A command shows only what it tests, as a word found in a list is there, never that it comes first. Give a command no promise it does not test, and leave that promise to its reading. Every task that says what the software does keeps a reading of that behaviour, an item checked seen, beside its commands, and no reading is ever dropped to make a task pass.\\n- An item's or a step's words stand alone: they name no item by its id, as UP1, and nothing only this ledger names. What an item rests on goes in its rests.\\n- Each item checked seen, command or person, each that needs opening, and each of the role unknown is carried by exactly one step, no earlier than the steps of the items it rests on. A declared commitment with no check, what you found, and an untouched rule are carried by none, but an item some step carries rests on each such commitment, at any depth: with none, nothing could ever pass it.\\n- Check by a command, never seen, an item that names an exact output, as a string, a number or a file's bytes, or that holds the program to how it was before, as a fix that makes the software keep what it already claimed, by a command that fails on the old code: the account a seen item is read against says neither, so such an item is never also a part to read.\\n- A command runs before the person's next message, so give only one measured to end within 5 seconds, and a plan's commands together within 10. Run slow suites, builds and live sessions apart, after approval.\\n- A command or a path rule is checked in one go, so its opening is false. Opening is for an item no command can settle at once.\\n- Where one step's work provides what other steps use, as an interface, a file format or a message, check that they fit by a contract: how contract, a command that fails while they do not, the provider's step words and the dependents'. No step carries a contract, and its command runs as any step it joins is done.\\n- What you propose rests on the declared commitment it serves, and a declared commitment rests on nothing you propose.\\n- One claim a row: a row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things. Split it into rows of one claim each. A list inside one claim, as «hours, minutes and seconds», is still one claim.\\n- A row's words begin with what the person gets or sees, never a file, a path or a flag: «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A row speaks of the software and its files, never of \\\"the person\\\". A question asks them as \\\"you\\\".\\n- An item the person settles by a question says what the software then does, as «Results at 0 °C and above stay as they are.», never what a word means: it is read against what changed, as any part is.\\n- Last, for each item checked seen, write for yourself the line the account of the finished change would hold for it. An item with no such line is checked another way, or asked.\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came. Nothing is ever deleted.",
     "laid": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}"
    },
    "saw": [],
    "step": {
     "kind": "the session",
     "text": "lays the request out"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Nothing is ever deleted.\", \"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"reads\": {\"parts\": 1, \"tasks\": 1, \"calls\": 24}}\n"
      },
      "args": [
       "1"
      ],
      "stdin": null,
      "verb": "show"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": {
     "asked": "Notes are listed in the order they came. Nothing is ever deleted.",
     "items": [
      {
       "check": null,
       "id": "UP1",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "commitment",
       "status": "established",
       "words": "Notes are listed in the order they came."
      },
      {
       "check": {
        "how": "seen",
        "words": "The list shows notes in the order they came."
       },
       "id": "IM1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "UP1",
         "kind": "item"
        },
        {
         "id": "FD1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list shows notes in the order they came."
      },
      {
       "check": {
        "command": "test -f pass",
        "how": "command",
        "words": "Run them."
       },
       "id": "EV1",
       "layer": "implementation",
       "opening": false,
       "provenance": "proposed",
       "rests": [
        {
         "id": "IM1",
         "kind": "item"
        }
       ],
       "role": "implementation",
       "status": "proposed",
       "words": "The list tests pass."
      },
      {
       "check": null,
       "id": "FD1",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The list is built in notes.py."
      },
      {
       "check": null,
       "id": "FD2",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "Notes are kept in notes.json."
      },
      {
       "check": null,
       "id": "FD3",
       "layer": "implementation",
       "opening": false,
       "provenance": "source_supported",
       "rests": [],
       "role": "implementation",
       "status": "observed",
       "words": "The README tells how to add a note."
      },
      {
       "check": null,
       "id": "UP2",
       "layer": "user_posture",
       "opening": false,
       "provenance": "declared",
       "rests": [],
       "role": "consequence",
       "status": "established",
       "words": "Nothing is ever deleted."
      }
     ],
     "laid": "0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe",
     "order": [
      {
       "carries": [
        "IM1",
        "EV1"
       ],
       "words": "The list keeps the order notes came in."
      }
     ],
     "reason": null,
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · pick · shop\n ❯ 1: Decide 1    2: Work 1    3: Found 4    4: Checks 1\n To answer\n ❯ Your words: Nothing is ever deleted.                                 │ Review\n     ↳ No task is made of them. Leave them out?                         │\n About {calls} reader calls.\n   OK, build it\n y: yes · n: no · enter change · 1–4 groups · h: help · esc close"
     }
    ],
    "step": {
     "kind": "the session",
     "text": "proposes a plan that makes no task of the second sentence"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       "1"
      ],
      "stdin": "{\"approved.json\":null,\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"check\": true, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"check\":true,\"waits\":false}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "step": {
     "kind": "you press",
     "text": "y"
    }
   },
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"29e9a51d2e8038c1173017ea5fa9c4c345ddc69cc3521147ba16e6f4b91c315c\\\",\\n  \\\"2c6a3003cae1ec7daa985aa1993c73c44f26212b9263ffa2fe54febf59023b58\\\",\\n  \\\"ae77811a05f3bc639677875c6cf18d742668548d850ce7570e71dc3743be92f2\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a89351c398f0d6ce\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"29e9a51d2e8038c1173017ea5fa9c4c345ddc69cc3521147ba16e6f4b91c315c\\\",\\n  \\\"2c6a3003cae1ec7daa985aa1993c73c44f26212b9263ffa2fe54febf59023b58\\\",\\n  \\\"ae77811a05f3bc639677875c6cf18d742668548d850ce7570e71dc3743be92f2\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a89351c398f0d6ce\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"restored\": []}\n"
      },
      "args": [
       "--session",
       "journey",
       "--waiting",
       ""
      ],
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"29e9a51d2e8038c1173017ea5fa9c4c345ddc69cc3521147ba16e6f4b91c315c\\\",\\n  \\\"2c6a3003cae1ec7daa985aa1993c73c44f26212b9263ffa2fe54febf59023b58\\\",\\n  \\\"ae77811a05f3bc639677875c6cf18d742668548d850ce7570e71dc3743be92f2\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a89351c398f0d6ce\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"check\": null, \"waits\": false}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"check\":null,\"waits\":false}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1  Notes are listed in the order they came.\nI said yes to:\n      Left out: Nothing is ever deleted."
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop · approved 1 task in shop"
     }
    ],
    "step": {
     "kind": "you press",
     "text": "o"
    }
   }
  ],
  "pending": false
 }
}
