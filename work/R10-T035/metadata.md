# Dutch podcast metadata evidence

Reviewed 30 November 2026. Catalogue fields are the link title, target URL,
creator credit, and format. The Dutch language requirement comes from the list
location. [Pinned catalogue](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/casts/free-podcasts-screencasts-nl.md#L1)

| Entry and field | Observed in Dutch catalogue | Verified value | Proposed catalogue value | Evidence source |
| --- | --- | --- | --- | --- |
| CodeKlets, title | `Code Klets` | Publisher styling is `CodeKlets` | `CodeKlets` | [Publisher site](https://codeklets.nl/) |
| CodeKlets, URL | `https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu?si=bc273e44deae4584` | The publisher links the same Spotify show ID without the query | `https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu` | [Publisher subscription links](https://codeklets.nl/#abonneren), [Spotify show](https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu) |
| CodeKlets, creator credit | `Bernard, Jonny, Kishen, Pauline, Wouter & Saber` | `Ivo, Kishen, Saber, Pauline, Bernard, Johnny & Wouter`. The publisher lists all seven and spells the co-host's name Johnny Dongelmans. | `Ivo, Kishen, Saber, Pauline, Bernard, Johnny & Wouter` | [Show creator credit](https://podcasts.apple.com/nl/podcast/codeklets/id1478629613), [Publisher's host roster](https://codeklets.nl/over-ons) |
| CodeKlets, format and language | `(podcast)` in Dutch list | Dutch developer podcast with a public web player | `(podcast)` in Dutch list | [Publisher site](https://codeklets.nl/) |
| Towards Data Science, title and credit | `TDS Team` and `The TDS team` | `Towards Data Science` and `The TDS team` | Use the existing English entry, which already has both values | [Spotify show](https://open.spotify.com/show/63diy2DtpHzQfeNVxAPZgU), [Show creator credit](https://podcasts.apple.com/us/podcast/towards-data-science/id1470952338), [English catalogue entry](https://github.com/s-and-ai-ru-6/free-programming-books/blob/20b8e06ef6acaf2c3c2886faa498984d90cb008e/casts/free-podcasts-screencasts-en.md#L100) |
| Towards Data Science, URL | `https://open.spotify.com/show/63diy2DtpHzQfeNVxAPZgU` | The Spotify URL resolves to the show titled `Towards Data Science`. The English entry already uses the publisher's URL. | Keep `https://towardsdatascience.com/podcast/home` in the existing English entry | [Spotify show](https://open.spotify.com/show/63diy2DtpHzQfeNVxAPZgU), [English catalogue entry](https://github.com/s-and-ai-ru-6/free-programming-books/blob/20b8e06ef6acaf2c3c2886faa498984d90cb008e/casts/free-podcasts-screencasts-en.md#L100) |
| Towards Data Science, format and language | `(podcast)` in Dutch list | English podcast | Remove the duplicate from the Dutch list and retain `(podcast)` in the English list | [Publisher's English episode notes](https://medium.com/data-science/data-science-at-deloitte-133457084a5), [Show and language metadata](https://www.listennotes.com/podcasts/towards-data-science-the-tds-team-_5QCF0xOKy4/), [English catalogue entry](https://github.com/s-and-ai-ru-6/free-programming-books/blob/20b8e06ef6acaf2c3c2886faa498984d90cb008e/casts/free-podcasts-screencasts-en.md#L100) |

Both Spotify show URLs were verified against their page titles or publisher
links. Spotify's oEmbed endpoint returned HTTP 200 for each show. The Towards
Data Science embed identified an episode also listed by Apple Podcasts. The
Dutch duplicate was removed because of the verified English-language listing.
