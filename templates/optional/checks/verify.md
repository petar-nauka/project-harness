# See the result

How an agent looks at its own result before it reports. This finds mistakes; it does not make the work ready. The verdict still belongs to the check of the task, made by a script or a person.

| What was made | How to look at it | What to look for |
|---|---|---|
| A web page | open it in a browser, once as wide as a phone and once as wide as a computer; take a picture of each and look at the picture | text cut off, an image that is missing, a link that goes nowhere, a button that does nothing |
| A text | read the draft from the top as its reader; open each source beside it | a figure, a date or a name that differs from the source; a condition that fell off; a term nobody explained |
| A document, slides or a PDF | turn every page into a picture and look at every page | an empty page, a table that runs off the edge, letters that became squares |
| A table or a data file | compute the totals again with a script; count the rows before and after; read three rows by eye | rows that disappeared, a number read as text, a date in the wrong order |
| A script or a program | run it on one real input and on one that must fail | an error that looks like a success |
| {what this project makes} | `{command}` | {the mistake that happened last time} |

## Rules here

- Look at the thing itself, not at the code or the text that made it.
- Fix what you find and look again. After three rounds stop, and say what is left.
- In the report, say what you looked at, how, and what you could not look at. "Not looked at" is a good answer; a guess is not.
- A mistake that {{OWNER}} finds after this becomes a row in the table.
