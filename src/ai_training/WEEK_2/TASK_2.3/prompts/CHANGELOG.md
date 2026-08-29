======================================================================
VERSION 1
Change: Baseline — bare instruction, no format specified at all.
----------------------------------------------------------------------
Prompt sent:
Extract the name, email, and requested date from this message: hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
----------------------------------------------------------------------
Actual output:
Name: Divyadharshini  
Email: divya27@gmail.com  
Requested Date: 03/04

======================================================================
VERSION 2
Change: Added explicit instruction to output JSON.
----------------------------------------------------------------------
Prompt sent:
Extract the name, email, and requested date from this message and return it as JSON: hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
----------------------------------------------------------------------
Actual output:
```json
{
  "name": "Divyadharshini",
  "email": "divya27@gmail.com",
  "requested_date": "03/04"
}
```

======================================================================
VERSION 3
Change: Added delimiter tags around the message (2.20), separating instruction from data.
----------------------------------------------------------------------
Prompt sent:
Extract the name, email, and requested date from the message below and return it as JSON.

<message>
hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
</message>
----------------------------------------------------------------------
Actual output:
```json
{
  "name": "Divyadharshini",
  "email": "divya27@gmail.com",
  "requested_date": "03/04"
}
```

======================================================================
VERSION 4
Change: DELIBERATE NEGATIVE INSTRUCTION (2.21) — added 'do not include any commentary or explanation' and 'do not wrap in markdown code fences'. Testing whether negative framing helps or backfires.
----------------------------------------------------------------------
Prompt sent:
Extract the name, email, and requested date from the message below and return it as JSON. Do not include any commentary or explanation. Do not wrap the JSON in markdown code fences.

<message>
hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
</message>
----------------------------------------------------------------------
Actual output:
{
  "name": "Divyadharshini",
  "email": "divya27@gmail.com",
  "requested_date": "03/04"
}

======================================================================
VERSION 5
Change: Replaced negative instructions with a positive constraint + one-shot example (2.18) showing the exact desired output shape.
----------------------------------------------------------------------
Prompt sent:
Extract structured data from the message below and return ONLY a JSON object in exactly this shape, nothing else:

Example: {"name": "Alex Lee", "email": "alex@example.com", "date": "2026-01-15"}

<message>
hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
</message>
----------------------------------------------------------------------
Actual output:
{"name": "Divyadharshini", "email": "divya27@gmail.com", "date": "2023-03-04"}

======================================================================
VERSION 6
Change: Added explicit handling instructions for missing/ambiguous fields (sarah's missing email, ambiguous 03/04 date format) — addresses 'assumed context' failure (2.24).
----------------------------------------------------------------------
Prompt sent:
Extract structured data from the message below and return ONLY a JSON object in exactly this shape, nothing else:

Example: {"name": "Alex Lee", "email": "alex@example.com", "date": "2026-01-15"}

If a field is mentioned but no value is given (e.g. someone's email is referenced but not stated), use null for that field. If a date is ambiguous between formats, use ISO 8601 (YYYY-MM-DD) and assume the current year is 2026.

<message>
hey it's Divyadharshini here (divya27@gmail.com), sorry for the late reply. can we push our call to 03/04? also loop in my colleague sarah if you can, not sure her email off hand
</message>
----------------------------------------------------------------------
Actual output:
{"name": "Divyadharshini", "email": "divya27@gmail.com", "date": "2026-03-04"}

