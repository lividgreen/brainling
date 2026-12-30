# The report form and its endpoint

A player of the game can send a line their creature said to its maker.
The form is in `site/report/`; the endpoint is the Worker `brainling-report`, live since 2026-12-30.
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
| `/report/<token>` with any other, `/report/form` | `site/report/index.html`: "This page opens from the game", with status 403 |
| `/report/`, and the form's style, script and font | the files themselves |

A token is good for 15 minutes from `iat`, with 5 minutes' tolerance for the phone's clock.

## What Send posts

`POST /api/v1/report`, same origin, `Content-Type: application/json`, no cookies, exactly these four strings:

```json
{ "token": "…", "n": "…", "reply": "Go away, that is a silly idea!", "answer": "rude" }
```

`answer` is one of `rude`, `danger`, `scary`, `other`. The Worker checks in this order, and an error carries `{"error": "<code>"}`:

| check | otherwise | what the form says or does |
| --- | --- | --- |
| the method is POST | 405 `method` | try again later |
| `Origin` is the site's own | 403 `origin` | try again later |
| the type is JSON | 415 `type` | try again later |
| the body is at most 8 KB | 413 `size` | try again later |
| the four keys, all strings, a known answer, 1 to 600 characters | 400 `body` | try again later |
| the token's signature and claims | 401 `token_bad` | try again later |
| `iat` is not in the future | 401 `token_ahead` | check the date on the phone; no more Send here |
| the token's age | 410 `token_old` | tap Report again in the game; no more Send here |
| `rh` fits `n` and `reply` | 400 `words` | try again later |
| the brake, about 10 a minute | 429 `many` | wait a minute; Send works again |
| the report did not come before | 409 `used` | it has arrived; no more Send here |
| at most 100 mails a day in all (UTC) | 429 `day_full` | tomorrow, from the game; no more Send here |
| the cap can be checked | 503 `unavailable`, nothing was sent | try again later; Send works again |
| the mail goes out | 502 `mail`, nothing went out | try again later; Send works again |
| it is known whether it went out | 502 `mail_unsure` | report it again from the game; no more Send here |

A report that passes is answered with 204.

## What is kept

- The mail, plain text, with the answer in its subject and the creature's words in its body alone.
- A count of the mails of each day, and the `rh` of each report, so that it is taken once.
  An `rh` is deleted by itself once its token has run out, 20 minutes after `iat`, which is at most 25 minutes after the report was sent, as the phone's clock may be up to 5 minutes ahead.
  Cloudflare may run the deletion up to a minute late.
  Such a database can be restored for up to 30 days.
- The creature's words, the answer and the nonce are never stored, and the Worker's own log lines hold an error code alone.

The Worker is `brainling-report`, in the repository of www.livid.work, on the routes `/report/*` and `/api/*`; the rest of the site stays static.
