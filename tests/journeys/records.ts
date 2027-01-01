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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 1, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [\"frame-loop: check «The list tests pass.» · failed at its last run\"], \"tasks\": [\"  ✗ failed  1  Notes are listed in the order they came.\", \"  · open    2  Notes can be exported.\"], \"added\": [], \"asks\": \"2\", \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · none of 2 tasks passed\\n  ✗ failed    1  Notes are listed in the order they came.\\n    ! not read   The list keeps the order notes came in.\\n  · open      2  Notes can be exported.\\n    · not done   Notes leave as files.\\n  ✗ failed       The list tests pass. · exit 1\\nClaude goes on with these.\", \"at\": 2001.5}, {\"said\": \"\", \"at\": 2002.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2002.5"
      ],
      "stdin": null,
      "verb": "drawn"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"id\": \"IM11\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP1\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The list shows notes in the order they came.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"id\": \"IM12\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP1\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"A new note appears last in the list.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"id\": \"IM13\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP1\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The README says the list keeps the order notes came in.\"}], \"rests\": [{\"id\": \"UP1\", \"kind\": \"item\"}], \"step\": 1}, \"narrows\": null, \"of\": \"Notes are listed in the order they came.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"], \"words\": \"It is not so that The list keeps the order notes came in.\"}}, \"words\": \"The list keeps the order notes came in.\", \"ask\": \"Keep this row as it stands, closed by you?\"}], \"holds\": [{\"command\": \"test -f pass\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"IM11\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\"}, \"piece\": \"The list keeps the order notes came in.\", \"words\": \"The list tests pass.\"}], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"af514780ec3e30799926520ab83a1073f458a624386862abe5cca2fc9e99456a\", \"state\": \"failed\", \"why\": null, \"address\": \"9daada87438ca527fa9f8e741d902defe1d22e5f50c50070ff301f6b50266c35\", \"told\": [\"failed · The list tests pass.\"]}], \"id\": \"2\"}, \"shown\": \"662caf13478cc5b28d117328b31707c088bf313b320f40f68d0d538ce1a472df\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":1,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[\"frame-loop: check «The list tests pass.» · failed at its last run\"],\"tasks\":[\"  ✗ failed  1  Notes are listed in the order they came.\",\"  · open    2  Notes can be exported.\"],\"added\":[],\"asks\":\"2\",\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · none of 2 tasks passed\\n  ✗ failed    1  Notes are listed in the order they came.\\n    ! not read   The list keeps the order notes came in.\\n  · open      2  Notes can be exported.\\n    · not done   Notes leave as files.\\n  ✗ failed       The list tests pass. · exit 1\\nClaude goes on with these.\",\"at\":2001.5},{\"said\":\"\",\"at\":2002.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n    ! not read   The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n    · not done   Notes leave as files.\n  ✗ failed       The list tests pass. · exit 1\nClaude goes on with these."
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n    ! not read   The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n    · not done   Notes leave as files.\n  ✗ failed       The list tests pass. · exit 1\nClaude goes on with these."
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop\n [1: Decide 1]\n What did not pass\n ❯ 1  The list keeps the order notes came in.                          │ Review\n     failed · The list tests pass.                                     │\n     ↳ Keep this row as it stands, closed by you?                      │\n   OK, save your answers · 1 left to answer\n y: yes · n: no · enter: change · d: details · esc: close"
     }
    ],
    "sent back": [
     "frame-loop · none of 2 tasks passed\n  ✗ failed    1  Notes are listed in the order they came.\n    ! not read   The list keeps the order notes came in.\n  · open      2  Notes can be exported.\n    · not done   Notes leave as files.\n  ✗ failed       The list tests pass. · exit 1\nClaude goes on with these."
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide  [2: Work 1]  3: Checks 1   4: Lenses 1\n I'd build                                                             │ Check\n   1  Notes are listed in the order they came.                         │\n        The list keeps the order notes came in.                        │\n ❯ OK, build it\n o: build · enter: build · 1–4: tabs · h: help · esc: close"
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"counted\": \"1 task\", \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\",\"at\":2001.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\n  ✓ passed    1  Notes are listed in the order they came.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\n                 beyond what you approved · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed    1  Notes are listed in the order they came.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · {spent}\n                 Notes are listed in the order they came. · {spent}\n    reviewer     Opus 5.6 at medium"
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
 "a-lens-found": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: no work changed · the check took 0 s for 1 model call, 110 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 2, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"4 model calls, 440 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 2 of 2 tasks passed · 0 s · 1 model call, 110 tokens\\n  ◦ addition  none found\\n    reviewer  Opus 5.6 at medium\", \"at\": 2002.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2002.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed · the check took 0 s for 1 model call, 110 tokens\",\"tension\":{\"open\":0,\"fulfilled\":2,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"4 model calls, 440 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 2 of 2 tasks passed · 0 s · 1 model call, 110 tokens\\n  ◦ addition  none found\\n    reviewer  Opus 5.6 at medium\",\"at\":2002.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 2, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 2 of 2 tasks passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ✓ passed    2  Notes can be exported.\\n  ◦ failures     «Two notes whose words make the same name leave as one file, and the second is lost with nothing said.»\\n                 notes.py:37\\n  ◦ security     nothing found in this change\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\\nClaude goes on with these.\", \"at\": 2001.5}]}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       },
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"drawn\": true}\n"
        },
        "args": [
         "journey",
         "2001.5"
        ],
        "stdin": null,
        "verb": "drawn"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":2,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 2 of 2 tasks passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ✓ passed    2  Notes can be exported.\\n  ◦ failures     «Two notes whose words make the same name leave as one file, and the second is lost with nothing said.»\\n                 notes.py:37\\n  ◦ security     nothing found in this change\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\\nClaude goes on with these.\",\"at\":2001.5}]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 of 2 tasks passed · 0 s · 3 model calls, 330 tokens\n  ✓ passed    1  Notes are listed in the order they came.\n  ✓ passed    2  Notes can be exported.\n  ◦ failures     «Two notes whose words make the same name leave as one file, and the second is lost with nothing said.»\n                 notes.py:37\n  ◦ security     nothing found in this change\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes leave as files. · 1 model call, 110 tokens\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium\nClaude goes on with these."
     },
     {
      "from": "Stop",
      "text": "frame-loop · 2 of 2 tasks passed · 0 s · 1 model call, 110 tokens\n  ◦ addition  none found\n    reviewer  Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 of 2 tasks passed · {time} · {spent}\n  ✓ passed    1  Notes are listed in the order they came.\n  ✓ passed    2  Notes can be exported.\n  ◦ failures     «{what the lens found}»\n                 notes.py:37\n  ◦ security     nothing found in this change\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · {spent}\n                 Notes leave as files. · {spent}\n                 Notes are listed in the order they came and 1 more · {spent}\nClaude goes on with these."
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 of 2 tasks passed · {time} · {spent}\n  ◦ addition  none found\n    reviewer  Opus 5.6 at medium"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "sent back": [
     "frame-loop · 2 of 2 tasks passed · 0 s · 3 model calls, 330 tokens\n  ✓ passed    1  Notes are listed in the order they came.\n  ✓ passed    2  Notes can be exported.\n  ◦ failures     «Two notes whose words make the same name leave as one file, and the second is lost with nothing said.»\n                 notes.py:37\n  ◦ security     nothing found in this change\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes leave as files. · 1 model call, 110 tokens\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium\nClaude goes on with these."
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 2, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"4 model calls, 440 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2003.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2003.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":2,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"4 model calls, 440 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2003.5}]}"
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
 "a-plan-finished": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"counted\": \"1 task\", \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"157032eead794c594b82cfe26b49f161a848b2ce3cef072eb50036b573590273\\\",\\n  \\\"80174b14f5184e33ddaad04ae20baa7c80b7706202b6bf81bd6c12f387d32494\\\",\\n  \\\"b041dd18396079212a787962599c9d1af8905200cdb44ef8c8127f0dd2c09e39\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2efb3a05eb6d6874\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "2efb3a05eb6d68745e1893e629c52ffe23c0a8fb420a0e100f42dafca77da975",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\",\"at\":2001.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\n  ✓ passed    1  Notes are listed in the order they came.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes are listed in the order they came. · 1 model call, 110 tokens\n                 beyond what you approved · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed    1  Notes are listed in the order they came.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · {spent}\n                 Notes are listed in the order they came. · {spent}\n    reviewer     Opus 5.6 at medium"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes can be searched.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"ba718aff2cb0a8c5374741b8856fa3cba4c4ab513871d06103f0da04cb6a307a\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d",
      "d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8"
     ],
     "title": "Search the notes"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"id\": \"2\", \"path\": \"/made-up/machine/proposals/2.json\", \"faults\": [], \"said\": \"frame-loop · proposal 2: kept\", \"laid\": \"886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Search the notes\", \"items\": [{\"words\": \"Notes can be searched.\", \"of\": \"Notes can be searched.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps a search of the notes.\", \"of\": \"Notes can be searched.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list prints the notes a search finds.\"], \"reversal\": {\"words\": \"It is not so that The list keeps a search of the notes.\", \"lines\": [\"It is not so that The list prints the notes a search finds.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The list prints the notes a search finds.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes a search finds.\"}}]}}], \"holds\": [{\"words\": \"The search tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps a search of the notes.\", \"ledger\": {\"id\": \"EV2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM2\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes can be searched.\", \"laid\": \"886d4572b0d36099b3fbeea917e5e2260504a4a95b27bfbf758dd2083ca41205\", \"items\": [{\"id\": \"UP2\", \"words\": \"Notes can be searched.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM2\", \"words\": \"The list prints the notes a search finds.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes a search finds.\"}, \"opening\": false}, {\"id\": \"EV2\", \"words\": \"The search tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM2\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps a search of the notes.\", \"carries\": [\"IM2\", \"EV2\"]}]}, \"id\": \"2\"}, \"shown\": \"624bef7431225745d590f7121725a3ac6cd0459fa753704e77a7c776d9a4bd30\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes can be searched.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2002.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2002.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d",
      "d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8",
      "ba718aff2cb0a8c5374741b8856fa3cba4c4ab513871d06103f0da04cb6a307a"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2002.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\", \"/made-up/shop/.frame/retired/c2fd4fa5df12c15b.json\"], \"approved\": 3, \"counted\": \"1 task\", \"retired\": \"1 finished plan retired\", \"said\": \"I approved the plan: 1 task, 1 command and 1 finished plan retired.\\n  1  Notes can be searched.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"01d30798c9d8b0cb996dd64a916a63f163a42618d3582b368aac4134732f9d6d\\\",\\n  \\\"0ca97735c074ef4c6f56182475b11781f67407470bab55c121b4cb706617f0e5\\\",\\n  \\\"593649ed58da4b32d73ff06014b546f7dabb68464e01607261679cd7098a037b\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes can be searched.\\\",\\n    \\\"The list keeps a search of the notes.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The search tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps a search of the notes.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV2\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM2\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"624bef7431225745\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "2",
       "--ticked",
       "0,1",
       "--shown",
       "624bef7431225745d590f7121725a3ac6cd0459fa753704e77a7c776d9a4bd30",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"6 model calls, 660 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 1, \"total\": 1, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes can be searched.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps a search of the notes. · 1 model call, 110 tokens\\n                 Notes can be searched. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\", \"at\": 2003.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2003.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 1 step, 1 passed · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"6 model calls, 660 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":1,\"total\":1,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\\n  ✓ passed    1  Notes can be searched.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps a search of the notes. · 1 model call, 110 tokens\\n                 Notes can be searched. · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\",\"at\":2003.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes can be searched. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes can be searched. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 1 task passed · 0 s · 3 model calls, 330 tokens\n  ✓ passed    1  Notes can be searched.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps a search of the notes. · 1 model call, 110 tokens\n                 Notes can be searched. · 1 model call, 110 tokens\n                 beyond what you approved · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 1 task passed · {time} · {spent}\n  ✓ passed    1  Notes can be searched.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps a search of the notes. · {spent}\n                 Notes can be searched. · {spent}\n    reviewer     Opus 5.6 at medium"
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
 "a-step-not-reviewed": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 1, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"5 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 3, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  ! not reviewed  2  Notes can be exported.\"], \"added\": [], \"asks\": \"2\", \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 1 of 2 tasks passed · 1 not reviewed · 0 s · 5 model calls, 330 tokens\\n  ✓ passed        1  Notes are listed in the order they came.\\n  ! not reviewed  2  Notes can be exported.\\n    ! not reviewed   Notes leave as files. · review gave no answer\\n  ◦ addition         none found\\n  ✓ held             checks 1 of 1\\n    review           The list keeps the order notes came in. · 1 model call, 110 tokens\\n                     Notes leave as files. · 2 model calls\\n                     Notes are listed in the order they came. · 1 model call, 110 tokens\\n                     beyond what you approved · 1 model call, 110 tokens\\n    reviewer         Opus 5.6 at medium\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"id\": \"IM21\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The export writes one file per note.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"id\": \"IM22\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"An export keeps a file that is already there.\"}], \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"step\": 2}, \"narrows\": null, \"of\": \"Notes can be exported.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"], \"words\": \"It is not so that Notes leave as files.\"}}, \"words\": \"Notes leave as files.\", \"ask\": \"Accept this as it stands, without a review?\"}], \"holds\": [], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"b66871f9791b8122b22377ffb4562d8647bf82b449b9b69376a3672dedca0ee7\", \"state\": \"unreviewed\", \"why\": \"review gave no answer\", \"address\": \"fd0daf23f045c278dad2c3e9cae09521f14bed5ba7fbc30ddff6d01b17d4d13d\", \"told\": [\"not reviewed · review gave no answer\"]}], \"id\": \"2\"}, \"shown\": \"12c4cf7dea80dfbcc974257abe65d7d1a70d3b7231f034107f914debf7b6bdca\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":1,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"5 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":3,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  ! not reviewed  2  Notes can be exported.\"],\"added\":[],\"asks\":\"2\",\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 1 of 2 tasks passed · 1 not reviewed · 0 s · 5 model calls, 330 tokens\\n  ✓ passed        1  Notes are listed in the order they came.\\n  ! not reviewed  2  Notes can be exported.\\n    ! not reviewed   Notes leave as files. · review gave no answer\\n  ◦ addition         none found\\n  ✓ held             checks 1 of 1\\n    review           The list keeps the order notes came in. · 1 model call, 110 tokens\\n                     Notes leave as files. · 2 model calls\\n                     Notes are listed in the order they came. · 1 model call, 110 tokens\\n                     beyond what you approved · 1 model call, 110 tokens\\n    reviewer         Opus 5.6 at medium\",\"at\":2001.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 1 of 2 tasks passed · 1 not reviewed · 0 s · 5 model calls, 330 tokens\n  ✓ passed        1  Notes are listed in the order they came.\n  ! not reviewed  2  Notes can be exported.\n    ! not reviewed   Notes leave as files. · review gave no answer\n  ◦ addition         none found\n  ✓ held             checks 1 of 1\n    review           The list keeps the order notes came in. · 1 model call, 110 tokens\n                     Notes leave as files. · 2 model calls\n                     Notes are listed in the order they came. · 1 model call, 110 tokens\n                     beyond what you approved · 1 model call, 110 tokens\n    reviewer         Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 1 of 2 tasks passed · 1 not reviewed · {time} · {spent}\n  ✓ passed        1  Notes are listed in the order they came.\n  ! not reviewed  2  Notes can be exported.\n    ! not reviewed   Notes leave as files. · review gave no answer\n  ◦ addition         none found\n  ✓ held             checks 1 of 1\n    review           The list keeps the order notes came in. · {spent}\n                     Notes leave as files. · {calls}\n                     Notes are listed in the order they came. · {spent}"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop\n [1: Decide 1]\n What did not pass\n ❯ 1  Notes leave as files.                                            │ Review\n     not reviewed · review gave no answer                              │\n     ↳ Accept this as it stands, without a review?                     │\n   OK, save your answers · 1 left to answer\n y: yes · n: no · enter: change · d: details · esc: close"
     }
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 1, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"5 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 3, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  ! not reviewed  2  Notes can be exported.\"], \"added\": [], \"asks\": \"2\", \"reviewers\": [], \"check\": null, \"reports\": []}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"id\": \"IM21\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The export writes one file per note.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"id\": \"IM22\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"An export keeps a file that is already there.\"}], \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"step\": 2}, \"narrows\": null, \"of\": \"Notes can be exported.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"], \"words\": \"It is not so that Notes leave as files.\"}}, \"words\": \"Notes leave as files.\", \"ask\": \"Accept this as it stands, without a review?\"}], \"holds\": [], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"b66871f9791b8122b22377ffb4562d8647bf82b449b9b69376a3672dedca0ee7\", \"state\": \"unreviewed\", \"why\": \"review gave no answer\", \"address\": \"fd0daf23f045c278dad2c3e9cae09521f14bed5ba7fbc30ddff6d01b17d4d13d\", \"told\": [\"not reviewed · review gave no answer\"]}], \"id\": \"2\"}, \"shown\": \"12c4cf7dea80dfbcc974257abe65d7d1a70d3b7231f034107f914debf7b6bdca\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     }
    ],
    "draft": null,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":1,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"5 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":3,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  ! not reviewed  2  Notes can be exported.\"],\"added\":[],\"asks\":\"2\",\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 1, \"said\": \"I answered in the picker:\\n  1  Notes leave as files. · accepted without a review\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\",\\n  \\\"75a7807b91a70e91fd6b36ae303ca2dfe9691cc9a0a52f73b8861ddd1efc5ba9\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"id\\\": \\\"IM11\\\",\\n        \\\"kind\\\": \\\"item\\\"\\n       }\\n      ],\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"status\\\": \\\"proposed\\\"\\n     },\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\",\\n     \\\"words\\\": \\\"The list tests pass.\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "2",
       "--ticked",
       "0",
       "--shown",
       "12c4cf7dea80dfbcc974257abe65d7d1a70d3b7231f034107f914debf7b6bdca"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 1, \"rest\": 0, \"unreviewed\": 1, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"5 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 3, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  ! not reviewed  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 not reviewed · the check took 0 s for 5 model calls, 330 tokens\",\"tension\":{\"open\":0,\"fulfilled\":1,\"rest\":0,\"unreviewed\":1,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"5 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":3,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  ! not reviewed  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I answered in the picker:\n  1  Notes leave as files. · accepted without a review"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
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
 "some-passed": {
  "faults": [],
  "frames": [
   {
    "calls": [
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: no work changed · the check took 0 s for 1 model call, 110 tokens\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"4 model calls, 440 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 4, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open    1  Notes are listed in the order they came. · done, check still to come\", \"  ✗ failed  2  Notes can be exported.\"], \"added\": [], \"asks\": \"2\", \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · none of 2 tasks passed · 0 s · 1 model call, 110 tokens\\n  ◦ addition  none found\\n    reviewer  Opus 5.6 at medium\", \"at\": 2002.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2002.5"
      ],
      "stdin": null,
      "verb": "drawn"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"id\": \"IM21\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The export writes one file per note.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"id\": \"IM22\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"An export keeps a file that is already there.\"}], \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"step\": 2}, \"narrows\": null, \"of\": \"Notes can be exported.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"], \"words\": \"It is not so that Notes leave as files.\"}}, \"words\": \"Notes leave as files.\", \"ask\": \"Keep this row as it stands, closed by you?\"}], \"holds\": [], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"b66871f9791b8122b22377ffb4562d8647bf82b449b9b69376a3672dedca0ee7\", \"state\": \"gap\", \"why\": \"«The line changes the work.»\", \"address\": \"fd0daf23f045c278dad2c3e9cae09521f14bed5ba7fbc30ddff6d01b17d4d13d\", \"told\": [\"failed · The export writes one file per note.\", \"«The line changes the work.»\"]}], \"id\": \"2\"}, \"shown\": \"e06a6b484bf212748850a7ecc3265f764c332ef04c957f655239f05c19a2ed96\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed · the check took 0 s for 1 model call, 110 tokens\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"4 model calls, 440 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":4,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open    1  Notes are listed in the order they came. · done, check still to come\",\"  ✗ failed  2  Notes can be exported.\"],\"added\":[],\"asks\":\"2\",\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · none of 2 tasks passed · 0 s · 1 model call, 110 tokens\\n  ◦ addition  none found\\n    reviewer  Opus 5.6 at medium\",\"at\":2002.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · done, check still to come\", \"  · open  2  Notes can be exported. · done, check still to come\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · done, check still to come\",\"  · open  2  Notes can be exported. · done, check still to come\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     },
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 open · 1 unlike the plan · the check took 0 s for 3 model calls, 330 tokens\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"3 model calls, 330 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 4, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open    1  Notes are listed in the order they came. · done, check still to come\", \"  ✗ failed  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · none of 2 tasks passed · 0 s · 3 model calls, 330 tokens\\n  · open      1  Notes are listed in the order they came. · done, check still to come\\n  ✗ failed    2  Notes can be exported.\\n    ✗ failed     The export writes one file per note.\\n                 «The line changes the work.»\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 2 model calls, 220 tokens\\n    reviewer     Opus 5.6 at medium\\nClaude goes on with these.\", \"at\": 2001.5}]}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       },
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"drawn\": true}\n"
        },
        "args": [
         "journey",
         "2001.5"
        ],
        "stdin": null,
        "verb": "drawn"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 1 passed, 1 open · 1 unlike the plan · the check took 0 s for 3 model calls, 330 tokens\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"3 model calls, 330 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":4,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open    1  Notes are listed in the order they came. · done, check still to come\",\"  ✗ failed  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · none of 2 tasks passed · 0 s · 3 model calls, 330 tokens\\n  · open      1  Notes are listed in the order they came. · done, check still to come\\n  ✗ failed    2  Notes can be exported.\\n    ✗ failed     The export writes one file per note.\\n                 «The line changes the work.»\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 2 model calls, 220 tokens\\n    reviewer     Opus 5.6 at medium\\nClaude goes on with these.\",\"at\":2001.5}]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · none of 2 tasks passed · 0 s · 3 model calls, 330 tokens\n  · open      1  Notes are listed in the order they came. · done, check still to come\n  ✗ failed    2  Notes can be exported.\n    ✗ failed     The export writes one file per note.\n                 «The line changes the work.»\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes leave as files. · 2 model calls, 220 tokens\n    reviewer     Opus 5.6 at medium\nClaude goes on with these."
     },
     {
      "from": "Stop",
      "text": "frame-loop · none of 2 tasks passed · 0 s · 1 model call, 110 tokens\n  ◦ addition  none found\n    reviewer  Opus 5.6 at medium"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · checking this turn's work · {spent so far, where any} · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · none of 2 tasks passed · {time} · {spent}\n  · open      1  Notes are listed in the order they came. · done, check still to come\n  ✗ failed    2  Notes can be exported.\n    ✗ failed     The export writes one file per note.\n                 «{what the reviewer said}»\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · {spent}\n                 Notes leave as files. · {spent}\n    reviewer     Opus 5.6 at medium\nClaude goes on with these."
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · none of 2 tasks passed · {time} · {spent}\n  ◦ addition  none found\n    reviewer  Opus 5.6 at medium"
     },
     {
      "kind": "at rest",
      "owner": "band",
      "text": ""
     }
    ],
    "sent back": [
     "frame-loop · none of 2 tasks passed · 0 s · 3 model calls, 330 tokens\n  · open      1  Notes are listed in the order they came. · done, check still to come\n  ✗ failed    2  Notes can be exported.\n    ✗ failed     The export writes one file per note.\n                 «The line changes the work.»\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes leave as files. · 2 model calls, 220 tokens\n    reviewer     Opus 5.6 at medium\nClaude goes on with these."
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
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"id\": \"IM21\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The export writes one file per note.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"id\": \"IM22\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"An export keeps a file that is already there.\"}], \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"step\": 2}, \"narrows\": null, \"of\": \"Notes can be exported.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"], \"words\": \"It is not so that Notes leave as files.\"}}, \"words\": \"Notes leave as files.\", \"ask\": \"Keep this row as it stands, closed by you?\"}], \"holds\": [], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"b66871f9791b8122b22377ffb4562d8647bf82b449b9b69376a3672dedca0ee7\", \"state\": \"gap\", \"why\": \"«The line changes the work.»\", \"address\": \"fd0daf23f045c278dad2c3e9cae09521f14bed5ba7fbc30ddff6d01b17d4d13d\", \"told\": [\"failed · The export writes one file per note.\", \"«The line changes the work.»\"]}], \"id\": \"2\"}, \"shown\": \"e06a6b484bf212748850a7ecc3265f764c332ef04c957f655239f05c19a2ed96\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"4 model calls, 440 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 4, \"total\": 5, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open    1  Notes are listed in the order they came. · done, check still to come\", \"  ✗ failed  2  Notes can be exported.\"], \"added\": [], \"asks\": \"2\", \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2003.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2003.5"
      ],
      "stdin": null,
      "verb": "drawn"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"settle\", \"place\": \"\", \"title\": \"settle\", \"items\": [{\"ledger\": {\"parts\": [{\"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"id\": \"IM21\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"The export writes one file per note.\"}, {\"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"id\": \"IM22\", \"layer\": \"implementation\", \"provenance\": \"proposed\", \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"role\": \"implementation\", \"status\": \"proposed\", \"words\": \"An export keeps a file that is already there.\"}], \"rests\": [{\"id\": \"UP2\", \"kind\": \"item\"}], \"step\": 2}, \"narrows\": null, \"of\": \"Notes can be exported.\", \"owner\": \"work\", \"predicts\": \"fulfilled\", \"step\": {\"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"maker\": \"ledger\", \"reversal\": {\"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"], \"words\": \"It is not so that Notes leave as files.\"}}, \"words\": \"Notes leave as files.\", \"ask\": \"Keep this row as it stands, closed by you?\"}], \"holds\": [], \"reason\": null, \"asks\": [{\"plan\": \"f00fe7a86528f285\", \"step\": \"b66871f9791b8122b22377ffb4562d8647bf82b449b9b69376a3672dedca0ee7\", \"state\": \"gap\", \"why\": \"«The line changes the work.»\", \"address\": \"fd0daf23f045c278dad2c3e9cae09521f14bed5ba7fbc30ddff6d01b17d4d13d\", \"told\": [\"failed · The export writes one file per note.\", \"«The line changes the work.»\"]}], \"id\": \"2\"}, \"shown\": \"e06a6b484bf212748850a7ecc3265f764c332ef04c957f655239f05c19a2ed96\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [], \"ticked\": {}, \"sieve\": \"\"}\n"
      },
      "args": [
       "2"
      ],
      "stdin": null,
      "verb": "show"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"4 model calls, 440 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":4,\"total\":5,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open    1  Notes are listed in the order they came. · done, check still to come\",\"  ✗ failed  2  Notes can be exported.\"],\"added\":[],\"asks\":\"2\",\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2003.5}]}"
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 2}, \"flags\": {\"off\": 2, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  – skipped  1  Notes are listed in the order they came.\", \"  – skipped  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 2 of 2 tasks skipped · check off\\n  – skipped  1  Notes are listed in the order they came.\\n  – skipped  2  Notes can be exported.\\n  ✓ held        checks 1 of 1\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":2},\"flags\":{\"off\":2,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  – skipped  1  Notes are listed in the order they came.\",\"  – skipped  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 2 of 2 tasks skipped · check off\\n  – skipped  1  Notes are listed in the order they came.\\n  – skipped  2  Notes can be exported.\\n  ✓ held        checks 1 of 1\",\"at\":2001.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"running command 1 of 1\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"running command 1 of 1\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 of 2 tasks skipped · check off\n  – skipped  1  Notes are listed in the order they came.\n  – skipped  2  Notes can be exported.\n  ✓ held        checks 1 of 1"
     }
    ],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "{spinner} frame-loop · running command 1 of 1 · {time}"
     },
     {
      "kind": "you see",
      "owner": "hooks",
      "text": "frame-loop · 2 of 2 tasks skipped · check off\n  – skipped  1  Notes are listed in the order they came.\n  – skipped  2  Notes can be exported.\n  ✓ held        checks 1 of 1"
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
       "stdout": "{\"switch\": \"on\", \"said\": \"frame-loop: check on\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · next turn's end\", \"  · open  2  Notes can be exported. · next turn's end\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · next turn's end\",\"  · open  2  Notes can be exported. · next turn's end\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came. · next turn's end\", \"  · open  2  Notes can be exported. · next turn's end\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came. · next turn's end\",\"  · open  2  Notes can be exported. · next turn's end\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "frame-loop: 2 tasks open\n  · open  1  Notes are listed in the order they came. · next turn's end\n  · open  2  Notes can be exported. · next turn's end"
     }
    ],
    "step": {
     "kind": "you type",
     "text": "/frame-loop"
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
       "stdout": "{\"line\": \"frame-loop: no work changed · the check took 0 s for 4 model calls, 440 tokens\", \"tension\": {\"open\": 0, \"fulfilled\": 2, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"4 model calls, 440 tokens\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 5, \"total\": 5, \"pieces\": 0}, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 2 of 2 tasks passed · 0 s · 4 model calls, 440 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ✓ passed    2  Notes can be exported.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\", \"at\": 2002.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2002.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed · the check took 0 s for 4 model calls, 440 tokens\",\"tension\":{\"open\":0,\"fulfilled\":2,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"4 model calls, 440 tokens\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":5,\"total\":5,\"pieces\":0},\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 2 of 2 tasks passed · 0 s · 4 model calls, 440 tokens\\n  ✓ passed    1  Notes are listed in the order they came.\\n  ✓ passed    2  Notes can be exported.\\n  ◦ addition     none found\\n  ✓ held         checks 1 of 1\\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\\n                 Notes leave as files. · 1 model call, 110 tokens\\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\\n                 beyond what you approved · 1 model call, 110 tokens\\n    reviewer     Opus 5.6 at medium\",\"at\":2002.5}]}"
    },
    "running": [
     {
      "calls": [
       {
        "answer": {
         "exitCode": 0,
         "stderr": "",
         "stdout": "{\"line\": \"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": {\"said\": \"checking this turn's work\", \"began\": 1000, \"at\": 1000, \"until\": 1600, \"pid\": 1, \"calls\": 0, \"tokens\": 0, \"spent\": \"\"}, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}"
        },
        "args": [
         "journey"
        ],
        "stdin": null,
        "verb": "line"
       }
      ],
      "files": {
       "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · held checks 1 of 1 · 2 steps, 2 skipped\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":{\"said\":\"checking this turn's work\",\"began\":1000,\"at\":1000,\"until\":1600,\"pid\":1,\"calls\":0,\"tokens\":0,\"spent\":\"\"},\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
      }
     }
    ],
    "saw": [
     {
      "from": "Stop",
      "text": "frame-loop · 2 of 2 tasks passed · 0 s · 4 model calls, 440 tokens\n  ✓ passed    1  Notes are listed in the order they came.\n  ✓ passed    2  Notes can be exported.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · 1 model call, 110 tokens\n                 Notes leave as files. · 1 model call, 110 tokens\n                 Notes are listed in the order they came and 1 more · 1 model call, 110 tokens\n                 beyond what you approved · 1 model call, 110 tokens\n    reviewer     Opus 5.6 at medium"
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
      "text": "frame-loop · 2 of 2 tasks passed · {time} · {spent}\n  ✓ passed    1  Notes are listed in the order they came.\n  ✓ passed    2  Notes can be exported.\n  ◦ addition     none found\n  ✓ held         checks 1 of 1\n    review       The list keeps the order notes came in. · {spent}\n                 Notes leave as files. · {spent}\n    reviewer     Opus 5.6 at medium"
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"Order means the time a note was added.\", \"The list prints the notes oldest first.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that Order means the time a note was added.\", \"It is not so that The list prints the notes oldest first.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"QU1\", \"layer\": \"user_posture\", \"role\": \"interpretation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"Order means the time a note was added.\", \"check\": {\"how\": \"person\", \"words\": \"You said order; I take it as the time added. OK?\"}, \"ask\": \"You said order; I take it as the time added. OK?\"}, {\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"QU1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list prints the notes oldest first.\", \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}}, {\"id\": \"UN1\", \"layer\": \"uncertainty\", \"role\": \"unknown\", \"provenance\": \"unverified\", \"status\": \"unknown\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"words\": \"Notes saved before this keep the order they had.\", \"check\": null, \"ask\": \"risk\"}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"evidence\", \"role\": \"evidence\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [{\"kind\": \"lines\", \"path\": \"notes.py\", \"from\": 1, \"to\": 1}]}], \"ledger\": {\"asked\": \"Notes are listed in the order they came.\", \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"QU1\", \"words\": \"Order means the time a note was added.\", \"layer\": \"user_posture\", \"role\": \"interpretation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"person\", \"words\": \"You said order; I take it as the time added. OK?\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"evidence\", \"role\": \"evidence\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [{\"kind\": \"lines\", \"path\": \"notes.py\", \"from\": 1, \"to\": 1}], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list prints the notes oldest first.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"QU1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list prints the notes oldest first.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"UN1\", \"words\": \"Notes saved before this keep the order they had.\", \"layer\": \"uncertainty\", \"role\": \"unknown\", \"provenance\": \"unverified\", \"status\": \"unknown\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"QU1\", \"IM1\", \"EV1\", \"UN1\"]}]}, \"id\": \"1\"}, \"shown\": \"2d4b223ed915e3d6a3cdaf7ab8335b4c1f90d37423256913c712ed94badef9b9\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n [1: Decide 2]  2: Work 1   3: Found 1   4: Checks 1   5: Lenses 1\n To answer\n ❯ 1a  You said order; I take it as the time added. OK?                │ Review\n Risks you take\n   1b  Notes saved before this keep the order they had. OK?            │ Review\n   OK, build it · 2 left to answer\n y: yes · n: no · enter: change · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide  [2: Work 1]  3: Found 1   4: Checks 1   5: Lenses 1\n I'd build                                                             │ Check\n   1  Notes are listed in the order they came.                         │\n        The list keeps the order notes came in.                        │\n ❯ OK, build it\n o: build · enter: build · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide  [2: Work 1]  3: Found 1   4: Checks 1   5: Lenses 1\n I'd build                                                             │ Check\n   1  Notes are listed in the order they came.                         │\n        The list keeps the order notes came in.                        │\n ❯ OK, build it\n ↑ ↓, tab, shift+tab  move between the rows of the group shown, and OK, build it\n in Decide, round again at either end\n pgup pgdn  move a page up or down the list\n a digit  show the tab of that number, as the bar counts the tabs that hold\n anything\n y  yes: answers the row under the cursor and goes to the next under review\n n  no: marks the row under the cursor no; OK then sends the rows marked no back\n as your change, and builds nothing\n enter  open a line under the row; enter in the empty line confirms a row under\n review, words send your change, and on OK it builds it\n o  build it, once nothing is left to review\n d  the details of the row: its steps, their parts and their checks\n space  tick or untick what a review looks for, in the tab Lenses\n h  this list; h again closes it\n esc  close this list, or the picker for now, nothing approved; /frame-loop\n reopens the picker as you left it\n h: close · esc: close"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide   2: Work 1  [3: Found 1]  4: Checks 1   5: Lenses 1\n Found\n ❯ The list is built in notes.py.                                       notes.py\n   OK, build it\n o: build · enter: change · d: details · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide   2: Work 1   3: Found 1  [4: Checks 1]  5: Lenses 1\n Checks\n ❯ The list tests pass.\n   OK, build it\n n: no · o: build · enter: change · d: details · h: help · esc: close"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Order means the time a note was added.\",\n     \"The list prints the notes oldest first.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that Order means the time a note was added.\",\n      \"It is not so that The list prints the notes oldest first.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"QU1\",\n      \"layer\": \"user_posture\",\n      \"role\": \"interpretation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       }\n      ],\n      \"words\": \"Order means the time a note was added.\",\n      \"check\": {\n       \"how\": \"person\",\n       \"words\": \"You said order; I take it as the time added. OK?\"\n      },\n      \"ask\": \"You said order; I take it as the time added. OK?\"\n     },\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"QU1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list prints the notes oldest first.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list prints the notes oldest first.\"\n      }\n     },\n     {\n      \"id\": \"UN1\",\n      \"layer\": \"uncertainty\",\n      \"role\": \"unknown\",\n      \"provenance\": \"unverified\",\n      \"status\": \"unknown\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"IM1\"\n       }\n      ],\n      \"words\": \"Notes saved before this keep the order they had.\",\n      \"check\": null,\n      \"ask\": \"risk\"\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"evidence\",\n   \"role\": \"evidence\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": [\n    {\n     \"kind\": \"lines\",\n     \"path\": \"notes.py\",\n     \"from\": 1,\n     \"to\": 1\n    }\n   ]\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came.\",\n  \"laid\": \"d6dd899966b716d0a40f0ed4404e0134e04f3c43aeaeae7cfb334de7405ebad8\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"QU1\",\n    \"words\": \"Order means the time a note was added.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"interpretation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"person\",\n     \"words\": \"You said order; I take it as the time added. OK?\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"evidence\",\n    \"role\": \"evidence\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [\n     {\n      \"kind\": \"lines\",\n      \"path\": \"notes.py\",\n      \"from\": 1,\n      \"to\": 1\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list prints the notes oldest first.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"QU1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list prints the notes oldest first.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"UN1\",\n    \"words\": \"Notes saved before this keep the order they had.\",\n    \"layer\": \"uncertainty\",\n    \"role\": \"unknown\",\n    \"provenance\": \"unverified\",\n    \"status\": \"unknown\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"QU1\",\n     \"IM1\",\n     \"EV1\",\n     \"UN1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide  [2: Work 1]  3: Found 1   4: Checks 1   5: Lenses 1\n I'd build                                                             │ Check\n ❯ 1  Notes are listed in the order they came.                         │\n        The list keeps the order notes came in.                        │\n   OK, build it\n n: no · o: build · enter: change · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"counted\": \"1 task\", \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"026e2973d61dcec760299a1ba0389d9d083f31069349bc7315c42784ecf25385\\\",\\n  \\\"a9f2d1add12bbb7f359d63a74a22cbcf3af675005ada3dc58aaf0e6452de2308\\\",\\n  \\\"ea48a3f72d6708696f62ca173177c8a75d46fff928a8602d730a4b48338d4ed1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2d4b223ed915e3d6\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "2d4b223ed915e3d6a3cdaf7ab8335b4c1f90d37423256913c712ed94badef9b9",
       "--lenses",
       "scope"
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
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"026e2973d61dcec760299a1ba0389d9d083f31069349bc7315c42784ecf25385\\\",\\n  \\\"a9f2d1add12bbb7f359d63a74a22cbcf3af675005ada3dc58aaf0e6452de2308\\\",\\n  \\\"ea48a3f72d6708696f62ca173177c8a75d46fff928a8602d730a4b48338d4ed1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2d4b223ed915e3d6\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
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
      "stdin": "{\"approved.json\":\"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"026e2973d61dcec760299a1ba0389d9d083f31069349bc7315c42784ecf25385\\\",\\n  \\\"a9f2d1add12bbb7f359d63a74a22cbcf3af675005ada3dc58aaf0e6452de2308\\\",\\n  \\\"ea48a3f72d6708696f62ca173177c8a75d46fff928a8602d730a4b48338d4ed1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"2d4b223ed915e3d6\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\",\"switch\":\"on\\n\"}",
      "verb": "look"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 2, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":2,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2001.5}]}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1   Notes are listed in the order they came.\nI said yes to:\n  1a  You said order; I take it as the time added. OK?\n  1b  Risk: Notes saved before this keep the order they had."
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order, and exported"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, and exported\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Notes can be exported.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\", \"A new note appears last in the list.\", \"The README says the list keeps the order notes came in.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\", \"It is not so that A new note appears last in the list.\", \"It is not so that The README says the list keeps the order notes came in.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM11\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}, {\"id\": \"IM12\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"A new note appears last in the list.\", \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}}, {\"id\": \"IM13\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"words\": \"The README says the list keeps the order notes came in.\", \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}}]}}, {\"words\": \"Notes leave as files.\", \"of\": \"Notes can be exported.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The export writes one file per note.\", \"An export keeps a file that is already there.\"], \"reversal\": {\"words\": \"It is not so that Notes leave as files.\", \"lines\": [\"It is not so that The export writes one file per note.\", \"It is not so that An export keeps a file that is already there.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM21\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"The export writes one file per note.\", \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}}, {\"id\": \"IM22\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"An export keeps a file that is already there.\", \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}]}}], \"reason\": null, \"found\": [], \"ledger\": {\"asked\": \"Notes are listed in the order they came, and notes can be exported.\", \"laid\": \"9744be5b6693e0f9b336f90a54838cc30bff08584ef2c466953589363ec76c82\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Notes can be exported.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM11\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"IM12\", \"words\": \"A new note appears last in the list.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"A new note appears last in the list.\"}, \"opening\": false}, {\"id\": \"IM13\", \"words\": \"The README says the list keeps the order notes came in.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"check\": {\"how\": \"seen\", \"words\": \"README.md tells that the list keeps the order notes came in.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM11\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"IM21\", \"words\": \"The export writes one file per note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"The export writes one file per note.\"}, \"opening\": false}, {\"id\": \"IM22\", \"words\": \"An export keeps a file that is already there.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"An export keeps a file that is already there.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM11\", \"IM12\", \"IM13\", \"EV1\"]}, {\"words\": \"Notes leave as files.\", \"carries\": [\"IM21\", \"IM22\"]}]}, \"id\": \"1\"}, \"shown\": \"f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came, and notes can be exported.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Notes can be exported.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"37332ecf4c9f740cb9db7d3289ee77ff083623a7e34f3fef9447f27071f5b6e0\\\",\\n  \\\"54d06aaff39e921e84e1c7ce3782aa2b05432172eede404d0d60a34eddcdf92e\\\",\\n  \\\"648e9908b75dbc18e7f8a4f5b2cbeda422280642ccdad45f48ee4ac72a513eec\\\",\\n  \\\"9bc28219c669c3022fa485262c6b9654400edfef654c7984a0b73c434ab450ee\\\",\\n  \\\"f6f0a6d635b55f7aa62c4d28297f565da33343d4c27dac490e918108e2e6cb31\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Notes can be exported.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Notes leave as files.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM11\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"f00fe7a86528f285\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "f00fe7a86528f285c80f6a03c762bc197e98b1baff029a067f947e2b3ed4ed60",
       "--lenses",
       "scope"
      ],
      "stdin": null,
      "verb": "approve"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[]}"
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
       "stdout": "{\"line\": \"frame-loop: this turn changed the work · 2 steps, 2 open · 2 of them not done\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 1}, \"alert\": \"frame-loop · 1 file’s changes weren’t linked to a task\", \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 5, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Notes can be exported.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"frame-loop · 2 tasks open\\n  1 file’s changes weren’t linked to a task\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: this turn changed the work · 2 steps, 2 open · 2 of them not done\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":1},\"alert\":\"frame-loop · 1 file’s changes weren’t linked to a task\",\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":5,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Notes can be exported.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"frame-loop · 2 tasks open\\n  1 file’s changes weren’t linked to a task\",\"at\":2001.5}]}"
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Nothing is ever deleted.\", \"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n [1: Decide 1]  2: Work 1   3: Found 4   4: Checks 1   5: Lenses 1\n To answer\n ❯ Your words: Nothing is ever deleted.                                │ Review\n     ↳ Nothing here is planned for it. Leave it for later?             │\n   OK, build it · 1 left to answer\n y: yes · n: no · enter: change · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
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
       "stdout": "{\"id\": \"2\", \"path\": \"/made-up/machine/proposals/2.json\", \"faults\": [], \"said\": \"frame-loop · proposal 2: kept\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\"}\n"
      },
      "args": [
       "/made-up/plugin-data/drafts/journey.json",
       "--waiting",
       "1"
      ],
      "stdin": null,
      "verb": "propose"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order, never deleted\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"Nothing is ever deleted.\", \"of\": \"Nothing is ever deleted.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}, {\"words\": \"Delete is refused.\", \"of\": \"Nothing is ever deleted.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"Deleting a note is refused.\"], \"reversal\": {\"words\": \"It is not so that Delete is refused.\", \"lines\": [\"It is not so that Deleting a note is refused.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 2, \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"parts\": [{\"id\": \"IM2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"words\": \"Deleting a note is refused.\", \"check\": {\"how\": \"seen\", \"words\": \"Deleting a note is refused.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM2\", \"words\": \"Deleting a note is refused.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP2\"}], \"check\": {\"how\": \"seen\", \"words\": \"Deleting a note is refused.\"}, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}, {\"words\": \"Delete is refused.\", \"carries\": [\"IM2\"]}]}, \"id\": \"2\"}, \"shown\": \"a57cea8be54d11934eaa994ae7034b1cefd33b6b7125bea72d060f6e23b4a737\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d",
      "0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
     "/made-up/machine/proposals/2.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order, never deleted\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"of\": \"Nothing is ever deleted.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP2\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  },\n  {\n   \"words\": \"Delete is refused.\",\n   \"of\": \"Nothing is ever deleted.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"Deleting a note is refused.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that Delete is refused.\",\n     \"lines\": [\n      \"It is not so that Deleting a note is refused.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 2,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM2\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP2\"\n       }\n      ],\n      \"words\": \"Deleting a note is refused.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"Deleting a note is refused.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM2\",\n    \"words\": \"Deleting a note is refused.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP2\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"Deleting a note is refused.\"\n    },\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   },\n   {\n    \"words\": \"Delete is refused.\",\n    \"carries\": [\n     \"IM2\"\n    ]\n   }\n  ]\n },\n \"id\": \"2\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n  1: Decide  [2: Work 2]  3: Found 3   4: Checks 1   5: Lenses 1\n I'd build                                                             │ Check\n   1  Notes are listed in the order they came.                         │\n        The list keeps the order notes came in.                        │\n   2  Nothing is ever deleted.                                         │\n        Delete is refused.                                             │\n ❯ OK, build it\n o: build · enter: build · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 5, \"counted\": \"2 tasks\", \"retired\": null, \"said\": \"I approved the plan: 2 tasks and 1 command.\\n  1  Notes are listed in the order they came.\\n  2  Nothing is ever deleted.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"073f60244bfe7d9ee6fb50cd067a28349751a6d380cdcea041e5b1aae3da88c9\\\",\\n  \\\"47ac09383d821c6d1e71ef3f16735c1a42844f8dac185bc60547e47e06f6da29\\\",\\n  \\\"5102d4d7128edb0de88e66685faf52cd199c05ebb2e7793971da179352204052\\\",\\n  \\\"5eb6642d43760bce94a6cd5873b5b70338178c2fadfdb03f73a962f6b8a1cfc2\\\",\\n  \\\"9a681fad546a10cc245dc95a75db84916eba4e7a624eac3a63fa4c006d0049d1\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"Nothing is ever deleted.\\\",\\n    \\\"The list keeps the order notes came in.\\\",\\n    \\\"Delete is refused.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a57cea8be54d1193\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "2",
       "--ticked",
       "0,1,2,3",
       "--shown",
       "a57cea8be54d11934eaa994ae7034b1cefd33b6b7125bea72d060f6e23b4a737",
       "--lenses",
       "scope"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 2, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 2, \"pieces\": 2}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\", \"  · open  2  Nothing is ever deleted.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":2,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":2,\"pieces\":2},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\",\"  · open  2  Nothing is ever deleted.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2001.5}]}"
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
       "stdout": "{\"folder\": \"/made-up/machine\"}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "where"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"changed\": true}\n"
      },
      "args": [],
      "stdin": null,
      "verb": "models"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": false, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":false,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": null, \"path\": null, \"faults\": [], \"lay\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\", \"laid\": \"7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d\", \"said\": \"Nothing of this call is kept, and the brief above asks for no plan yet. Think the request through with it first, and keep apart what they asked for, what you assume and what you do not know yet. Then look up the code and the evidence that bears on it, go back over the gaps, and lay everything out as you find it, the order of work last. Send that matrix in the next propose call, with a title and, for a change to approved work, the reason. frame-loop builds the plan from it.\\n\\nThe propose tool and its fields say how to word a row and which check fits. The rest is here.\\n\\nLabels\\n- The four labels of an item are yours to give, each as you find it, never to fit a plan you have in mind. frame-loop makes none up and changes none.\\n- The layer says what an item is about, and the role what it does in the plan. The provenance says where it came from, `source_supported` from what you read or ran, and the status how it stands now.\\n- Keep what they declared apart from what you read into it. A reading of theirs to settle is an interpretation, checked by a question to them.\\n- Say what you cannot know yet as an unknown, and what follows from the work as a consequence. Neither is to be left out because nobody asked for it.\\n\\nRows\\n- Use the same word for the same thing in every row.\\n- A row with a semicolon, a colon before a clause, or a list joined by commas and \\\"and\\\" may say several things, and is then several rows. A list inside one claim, as «hours, minutes and seconds», is still one.\\n- A row says what they get, as «The clock prints seconds when asked.», never «clock.py recognizes --seconds.»\\n- A step says what its work makes so, as «The list keeps the order notes came in.», never an activity, as «Sorting the list», nor a figure of speech, as «stays green».\\n- An item the person settles by a question says what the software then does, as «Only results below 0 °C are rounded.», never what a word means.\\n- A risk says what could go wrong for them.\\n\\nChecks\\n- What you do while you work and what anything costs show in no code change. Check them by a command, ask the person, or leave them out.\\n- A fix that makes the software keep what it already claimed shows nothing new in its change. Check it by a command that fails on the old code.\\n- A task that is an exact fact alone, as a file's digest or a version string, takes a command as its own check. Where no command can show it, leave it with none, and it passes with its work.\\n- A command that finds a word in a list shows it is there, never that it comes first. Leave what a command does not test to the review.\\n- Keep every item the work needs, and drop none to make a task pass.\\n- A document they ask for gets a step of its own, checked by a command, as a search for its words. Where a step changes documents and code, only the code is reviewed, while commands and path rules hold over both.\\n- Where other steps use what one step makes, as an interface, a file format or a message, check that they fit by a contract. Its command runs as any step it names is done.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [],
     "title": "Notes in order"
    },
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}"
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
       "stdout": "{\"id\": \"1\", \"path\": \"/made-up/machine/proposals/1.json\", \"faults\": [], \"said\": \"frame-loop · proposal 1: kept\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\"}\n"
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
       "stdout": "{\"proposal\": {\"kind\": \"piece\", \"place\": \"\", \"title\": \"Notes in order\", \"items\": [{\"words\": \"Notes are listed in the order they came.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"parts\", \"step\": null, \"predicts\": \"fulfilled\", \"ledger\": {\"id\": \"UP1\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}}, {\"words\": \"The list keeps the order notes came in.\", \"of\": \"Notes are listed in the order they came.\", \"narrows\": null, \"owner\": \"work\", \"step\": {\"maker\": \"ledger\", \"lines\": [\"The list shows notes in the order they came.\"], \"reversal\": {\"words\": \"It is not so that The list keeps the order notes came in.\", \"lines\": [\"It is not so that The list shows notes in the order they came.\"]}}, \"predicts\": \"fulfilled\", \"ledger\": {\"step\": 1, \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}], \"parts\": [{\"id\": \"IM1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"words\": \"The list shows notes in the order they came.\", \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}}]}}], \"holds\": [{\"words\": \"The list tests pass.\", \"command\": \"test -f pass\", \"piece\": \"The list keeps the order notes came in.\", \"ledger\": {\"id\": \"EV1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}]}}], \"reason\": null, \"found\": [{\"words\": \"The list is built in notes.py.\", \"id\": \"FD1\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Notes are kept in notes.json.\", \"id\": \"FD2\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"The README tells how to add a note.\", \"id\": \"FD3\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": []}, {\"words\": \"Nothing is ever deleted.\", \"id\": \"UP2\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": []}], \"ledger\": {\"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\", \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\", \"items\": [{\"id\": \"UP1\", \"words\": \"Notes are listed in the order they came.\", \"layer\": \"user_posture\", \"role\": \"commitment\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"IM1\", \"words\": \"The list shows notes in the order they came.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"UP1\"}, {\"kind\": \"item\", \"id\": \"FD1\"}], \"check\": {\"how\": \"seen\", \"words\": \"The list shows notes in the order they came.\"}, \"opening\": false}, {\"id\": \"EV1\", \"words\": \"The list tests pass.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"proposed\", \"status\": \"proposed\", \"rests\": [{\"kind\": \"item\", \"id\": \"IM1\"}], \"check\": {\"how\": \"command\", \"words\": \"Run them.\", \"command\": \"test -f pass\"}, \"opening\": false}, {\"id\": \"FD1\", \"words\": \"The list is built in notes.py.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD2\", \"words\": \"Notes are kept in notes.json.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"FD3\", \"words\": \"The README tells how to add a note.\", \"layer\": \"implementation\", \"role\": \"implementation\", \"provenance\": \"source_supported\", \"status\": \"observed\", \"rests\": [], \"check\": null, \"opening\": false}, {\"id\": \"UP2\", \"words\": \"Nothing is ever deleted.\", \"layer\": \"user_posture\", \"role\": \"consequence\", \"provenance\": \"declared\", \"status\": \"established\", \"rests\": [], \"check\": null, \"opening\": false}], \"order\": [{\"words\": \"The list keeps the order notes came in.\", \"carries\": [\"IM1\", \"EV1\"]}]}, \"id\": \"1\"}, \"shown\": \"a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491\", \"check\": \"on\", \"settled\": [], \"leaves\": [], \"revision\": null, \"full\": \"\", \"blocking\": [], \"filters\": [], \"lenses\": [{\"name\": \"scope\", \"asks\": \"Reviews each change against the plan you approved\", \"on\": true, \"by\": \"Opus 5.6 · code sent to Anthropic\", \"papers\": \"Opus 5.6 · code sent to Anthropic\", \"more\": [\"Opus 5.6 at medium\", \"on your Claude sign-in\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"security\", \"asks\": \"Looks for unauthorized access and exposed secrets or personal data\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"concurrency\", \"asks\": \"Looks for simultaneous operations that interfere with each other\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"failures\", \"asks\": \"Looks for data loss caused by errors, interruptions or upgrades\", \"on\": false, \"by\": \"same as Scope\", \"papers\": \"same as Scope · code and documents sent to Anthropic\", \"more\": [\"reviewed together with Scope, in one call\"], \"who\": \"opus medium\", \"once\": false, \"apart\": false}, {\"name\": \"documents\", \"asks\": \"Lets the lenses read changed documents as well\", \"on\": false, \"note\": \"only the lenses read documents · accuracy not yet measured\"}], \"ticked\": {\"plan\": \"up to {n} for the plan, with one review per step and no retries\", \"again\": \"{n} for each later revision of a step\", \"papers\": \"up to one additional call for a step that changes documents\", \"later\": \"the same reviewer also sees later revisions for {lenses}\"}, \"sieve\": \"Notes are listed in the order they came. Nothing is ever deleted.\\n\\nLay everything you propose or find on these.\\n\\nLAYERS = user_posture, product_posture, sponsor_posture, architecture,\\n         implementation, evidence, uncertainty, consequence\\nROLES = commitment, interpretation, implementation, evidence, unknown, consequence\\nPROVENANCE = declared, source_supported, proposed, unverified\\nSTATUSES = established, observed, proposed, disputed, unknown, missing\\nREF_KINDS = lines, item, external\\n\\nGive each item an id, its layer, role, provenance and status, and what it rests on:\\na file with its lines, another item, or nothing. Leave out a layer that holds nothing.\\n\\nBeside each proposed item say how it is checked. Mark the ones that cannot be\\nchecked in one go as needing opening.\\n\\nClose with the order of work, each step naming the items it carries.\"}\n"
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
       "stdout": "{\"line\": \"\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": []}\n"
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
     "laid": [
      "7f61bba5b7c3fc873e0761c79e30c7f63699ad1765776521acf1126fdaf3327d"
     ],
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
     "/made-up/machine/live/journey.json": "{\"line\":\"\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[]}",
     "/made-up/machine/proposals/1.json": "{\n \"kind\": \"piece\",\n \"place\": \"\",\n \"title\": \"Notes in order\",\n \"items\": [\n  {\n   \"words\": \"Notes are listed in the order they came.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"parts\",\n   \"step\": null,\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"id\": \"UP1\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": []\n   }\n  },\n  {\n   \"words\": \"The list keeps the order notes came in.\",\n   \"of\": \"Notes are listed in the order they came.\",\n   \"narrows\": null,\n   \"owner\": \"work\",\n   \"step\": {\n    \"maker\": \"ledger\",\n    \"lines\": [\n     \"The list shows notes in the order they came.\"\n    ],\n    \"reversal\": {\n     \"words\": \"It is not so that The list keeps the order notes came in.\",\n     \"lines\": [\n      \"It is not so that The list shows notes in the order they came.\"\n     ]\n    }\n   },\n   \"predicts\": \"fulfilled\",\n   \"ledger\": {\n    \"step\": 1,\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     }\n    ],\n    \"parts\": [\n     {\n      \"id\": \"IM1\",\n      \"layer\": \"implementation\",\n      \"role\": \"implementation\",\n      \"provenance\": \"proposed\",\n      \"status\": \"proposed\",\n      \"rests\": [\n       {\n        \"kind\": \"item\",\n        \"id\": \"UP1\"\n       },\n       {\n        \"kind\": \"item\",\n        \"id\": \"FD1\"\n       }\n      ],\n      \"words\": \"The list shows notes in the order they came.\",\n      \"check\": {\n       \"how\": \"seen\",\n       \"words\": \"The list shows notes in the order they came.\"\n      }\n     }\n    ]\n   }\n  }\n ],\n \"holds\": [\n  {\n   \"words\": \"The list tests pass.\",\n   \"command\": \"test -f pass\",\n   \"piece\": \"The list keeps the order notes came in.\",\n   \"ledger\": {\n    \"id\": \"EV1\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ]\n   }\n  }\n ],\n \"reason\": null,\n \"found\": [\n  {\n   \"words\": \"The list is built in notes.py.\",\n   \"id\": \"FD1\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Notes are kept in notes.json.\",\n   \"id\": \"FD2\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"The README tells how to add a note.\",\n   \"id\": \"FD3\",\n   \"layer\": \"implementation\",\n   \"role\": \"implementation\",\n   \"provenance\": \"source_supported\",\n   \"status\": \"observed\",\n   \"rests\": []\n  },\n  {\n   \"words\": \"Nothing is ever deleted.\",\n   \"id\": \"UP2\",\n   \"layer\": \"user_posture\",\n   \"role\": \"consequence\",\n   \"provenance\": \"declared\",\n   \"status\": \"established\",\n   \"rests\": []\n  }\n ],\n \"ledger\": {\n  \"asked\": \"Notes are listed in the order they came. Nothing is ever deleted.\",\n  \"laid\": \"0db8e84666221d49652c6ecafcc58d5609c4c134088739a9d2a2f493bd14fffe\",\n  \"items\": [\n   {\n    \"id\": \"UP1\",\n    \"words\": \"Notes are listed in the order they came.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"commitment\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"IM1\",\n    \"words\": \"The list shows notes in the order they came.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"UP1\"\n     },\n     {\n      \"kind\": \"item\",\n      \"id\": \"FD1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"seen\",\n     \"words\": \"The list shows notes in the order they came.\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"EV1\",\n    \"words\": \"The list tests pass.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"proposed\",\n    \"status\": \"proposed\",\n    \"rests\": [\n     {\n      \"kind\": \"item\",\n      \"id\": \"IM1\"\n     }\n    ],\n    \"check\": {\n     \"how\": \"command\",\n     \"words\": \"Run them.\",\n     \"command\": \"test -f pass\"\n    },\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD1\",\n    \"words\": \"The list is built in notes.py.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD2\",\n    \"words\": \"Notes are kept in notes.json.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"FD3\",\n    \"words\": \"The README tells how to add a note.\",\n    \"layer\": \"implementation\",\n    \"role\": \"implementation\",\n    \"provenance\": \"source_supported\",\n    \"status\": \"observed\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   },\n   {\n    \"id\": \"UP2\",\n    \"words\": \"Nothing is ever deleted.\",\n    \"layer\": \"user_posture\",\n    \"role\": \"consequence\",\n    \"provenance\": \"declared\",\n    \"status\": \"established\",\n    \"rests\": [],\n    \"check\": null,\n    \"opening\": false\n   }\n  ],\n  \"order\": [\n   {\n    \"words\": \"The list keeps the order notes came in.\",\n    \"carries\": [\n     \"IM1\",\n     \"EV1\"\n    ]\n   }\n  ]\n },\n \"id\": \"1\"\n}\n"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": " frame-loop · shop                                               lenses · Scope\n [1: Decide 1]  2: Work 1   3: Found 4   4: Checks 1   5: Lenses 1\n To answer\n ❯ Your words: Nothing is ever deleted.                                │ Review\n     ↳ Nothing here is planned for it. Leave it for later?             │\n   OK, build it · 1 left to answer\n y: yes · n: no · enter: change · 1–5: tabs · h: help · esc: close"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 0, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": null, \"faults\": [], \"tasks\": [], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": true, \"reports\": [{\"said\": \"\", \"at\": 2000.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2000.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":0,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":null,\"faults\":[],\"tasks\":[],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":true,\"reports\":[{\"said\":\"\",\"at\":2000.5}]}",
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
       "stdout": "{\"written\": [\"/made-up/shop/.frame/frame.json\"], \"approved\": 3, \"counted\": \"1 task\", \"retired\": null, \"said\": \"I approved the plan: 1 task and 1 command.\\n  1  Notes are listed in the order they came.\", \"word\": {\"approved.json\": \"{\\n \\\"version\\\": 1,\\n \\\"ticked\\\": [\\n  \\\"29e9a51d2e8038c1173017ea5fa9c4c345ddc69cc3521147ba16e6f4b91c315c\\\",\\n  \\\"2c6a3003cae1ec7daa985aa1993c73c44f26212b9263ffa2fe54febf59023b58\\\",\\n  \\\"ae77811a05f3bc639677875c6cf18d742668548d850ce7570e71dc3743be92f2\\\"\\n ],\\n \\\"sets\\\": {\\n  \\\"\\\": {\\n   \\\"claims\\\": [\\n    \\\"Notes are listed in the order they came.\\\",\\n    \\\"The list keeps the order notes came in.\\\"\\n   ],\\n   \\\"holds\\\": [\\n    {\\n     \\\"words\\\": \\\"The list tests pass.\\\",\\n     \\\"command\\\": \\\"test -f pass\\\",\\n     \\\"piece\\\": \\\"The list keeps the order notes came in.\\\",\\n     \\\"ledger\\\": {\\n      \\\"id\\\": \\\"EV1\\\",\\n      \\\"layer\\\": \\\"implementation\\\",\\n      \\\"role\\\": \\\"implementation\\\",\\n      \\\"provenance\\\": \\\"proposed\\\",\\n      \\\"status\\\": \\\"proposed\\\",\\n      \\\"rests\\\": [\\n       {\\n        \\\"kind\\\": \\\"item\\\",\\n        \\\"id\\\": \\\"IM1\\\"\\n       }\\n      ]\\n     },\\n     \\\"plan\\\": \\\"a89351c398f0d6ce\\\"\\n    }\\n   ]\\n  }\\n }\\n}\\n\", \"switch\": \"on\\n\"}}\n"
      },
      "args": [
       "1",
       "--ticked",
       "0,1",
       "--shown",
       "a89351c398f0d6ce5c5883f815dd4d1909ba9a2af48f89dc06d707d4ecd40491",
       "--lenses",
       "scope"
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
       "stdout": "{\"line\": \"frame-loop: no work changed\", \"tension\": {\"open\": 1, \"fulfilled\": 0, \"rest\": 0, \"unreviewed\": 0, \"skipped\": 0}, \"flags\": {\"off\": 0, \"opened\": 0, \"outside\": 0, \"unplanned\": 0, \"failing\": 0, \"leftout\": 0, \"unlike\": 0, \"unlinked\": 0}, \"alert\": null, \"now\": null, \"spent\": \"\", \"units\": {\"seconds\": \"{n} s\", \"minutes\": \"{n} m\", \"both\": \"{m} m {n} s\"}, \"unapproved\": null, \"parts\": {\"passed\": 0, \"total\": 1, \"pieces\": 1}, \"faults\": [], \"tasks\": [\"  · open  1  Notes are listed in the order they came.\"], \"added\": [], \"asks\": null, \"reviewers\": [], \"check\": null, \"reports\": [{\"said\": \"\", \"at\": 2001.5}]}\n"
      },
      "args": [
       "journey"
      ],
      "stdin": null,
      "verb": "line"
     },
     {
      "answer": {
       "exitCode": 0,
       "stderr": "",
       "stdout": "{\"drawn\": true}\n"
      },
      "args": [
       "journey",
       "2001.5"
      ],
      "stdin": null,
      "verb": "drawn"
     }
    ],
    "draft": null,
    "ended": true,
    "files": {
     "/made-up/machine/live/journey.json": "{\"line\":\"frame-loop: no work changed\",\"tension\":{\"open\":1,\"fulfilled\":0,\"rest\":0,\"unreviewed\":0,\"skipped\":0},\"flags\":{\"off\":0,\"opened\":0,\"outside\":0,\"unplanned\":0,\"failing\":0,\"leftout\":0,\"unlike\":0,\"unlinked\":0},\"alert\":null,\"now\":null,\"spent\":\"\",\"units\":{\"seconds\":\"{n} s\",\"minutes\":\"{n} m\",\"both\":\"{m} m {n} s\"},\"unapproved\":null,\"parts\":{\"passed\":0,\"total\":1,\"pieces\":1},\"faults\":[],\"tasks\":[\"  · open  1  Notes are listed in the order they came.\"],\"added\":[],\"asks\":null,\"reviewers\":[],\"check\":null,\"reports\":[{\"said\":\"\",\"at\":2001.5}]}"
    },
    "saw": [],
    "see": [
     {
      "kind": "you see",
      "owner": "band",
      "text": "I approved the plan: 1 task and 1 command.\n  1  Notes are listed in the order they came.\nI said yes to:\n     Left out: Nothing is ever deleted."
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
