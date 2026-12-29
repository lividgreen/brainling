# The report form and its endpoint

A player of the game can send a line their creature said to its maker.
The form is in `site/report/`; the endpoint is a Worker that does not exist yet.
This file is the contract between the game, the form and the Worker. It is not a page of the site.

## The address the game opens

`https://brainling.livid.work/report/<token>#v=1&n=<nonce>&r=<line>`

- `<token>` is a JWT signed with RS256, header `alg`, `typ`, `kid`, with the claims `iss` "brainling", `aud` "report", `iat`, `ver` (the game's version) and `rh`.
- `rh` is the base64url of SHA-256 over `<nonce>.<line>` in UTF-8. The token holds no words of the creature's.
- `<nonce>` is 16 random bytes in base64url. `<line>` is 1 to 600 characters, percent-encoded, a `+` as `%2B`.
- Browsers send nothing after `#` to a server, so the line stays on the phone until Send is pressed.

## What is shown

| address | answer |
| --- | --- |
| `/report/<token>` with a good token | `site/report/form.html`, not cached |
| `/report/<token>` with any other, `/report/form` | `site/report/index.html`: "This page opens from the game" |
| `/report/`, and the form's style, script and font | the files themselves |

A token is good for 15 minutes from `iat`, with 5 minutes' tolerance for the phone's clock.

## What Send posts

`POST /api/v1/report`, same origin, `Content-Type: application/json`, no cookies, exactly these four strings:

```json
{ "token": "…", "n": "…", "reply": "Go away, that is a silly idea!", "answer": "rude" }
```

`answer` is one of `rude`, `danger`, `scary`, `other`. The Worker checks in this order:

| check | otherwise |
| --- | --- |
| the method is POST | 405 |
| `Origin` is the site's own | 403 |
| the type is JSON | 415 |
| the body is at most 8 KB | 413 |
| the four keys, all strings, a known answer, 1 to 600 characters | 400 |
| the token's signature and claims | 401 `token_bad`, or `token_ahead` where `iat` is in the future |
| the token's age | 410 `token_old` |
| `rh` fits `n` and `reply` | 400 |
| the limits | 429 |
| the mail is accepted | 502 |

A report that passes is answered with 204. An error carries `{"error": "<code>"}`, by which the form chooses its words.

The mail is plain text, with the answer in its subject and the creature's words in its body alone.
Nothing is stored, and no body, address or token is logged.
