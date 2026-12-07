# Christmas Books for Amazon KDP: $0 to Publish

Four print-ready Christmas paperbacks, built for the 2026 holiday season. They are sold through
**Amazon KDP (Kindle Direct Publishing)**, which charges **nothing** to publish. Amazon prints
each copy only when someone orders it and subtracts the printing cost from the sale. You never
buy stock, pay fees, or ship anything. You get paid a royalty on each sale.

| # | Book | Pages | Price | Est. royalty per sale* | Who buys it |
|---|------|------:|------:|------:|---|
| 1 | Large Print Christmas Word Search for Adults & Seniors | 66 | $9.99 | ~$3.15 | Gifts for grandparents and parents |
| 2 | Christmas Sudoku Large Print (100 puzzles) | 70 | $9.99 | ~$3.15 | Stocking stuffers for adults |
| 3 | Christmas Activity Book for Kids Ages 4-8 | 54 | $9.99 | ~$3.15 | Kids' stocking stuffers |
| 4 | Our Family Christmas Memory Book (10-year keepsake) | 48 | $12.99 | ~$4.95 | New parents, families, grandparents |

\*Royalty = 60% of list price − printing cost. An 8.5×11 black-and-white book with 24–108 pages
costs about $2.84 to print in the US. **KDP shows the exact royalty on the Pricing page before you
publish, so check it there.** Pricing at **$9.99 or more** keeps you in the 60% tier. Below $9.99,
KDP pays only 50%.

## Why these four

Based on research into what's selling this season:
- Christmas **activity, puzzle and coloring books** are the top low-cost Q4 sellers on KDP.
- Broad niches like "Christmas coloring book" are crowded (50,000+ results). Specific phrases
  like **"large print Christmas word search"** and **"Christmas activity book ages 4-8"** have more room.
- Gift books for **grandparents** (large-print word search and sudoku) and **keepsake journals** are
  common stocking-stuffer and gift purchases.

## Publish tonight: step by step

KDP reviews a new paperback in **up to 72 hours**, often faster. Submit everything today.

1. **Create your free account** at https://kdp.amazon.com (use your normal Amazon login).
   Finish the **tax interview** and add **bank details** under *Your Account*. You can't publish without them.
2. Click **+ Create → Paperback**.
3. **Page 1 (Details):** copy the title, subtitle, description, keywords and categories from
   [`LISTINGS.md`](LISTINGS.md). Enter your author or pen name.
4. **Page 2 (Content):**
   - ISBN → **Get a free KDP ISBN**
   - Print options → **Black & white interior, white paper**, **8.5 x 11 in**, **No bleed**, Matte cover
   - Manuscript → upload `output/<book>/interior.pdf`
   - Cover → **"Upload a cover you already have"** → upload `output/<book>/cover.pdf`
   - AI content question → **Yes** (see LISTINGS.md)
   - Click **Launch Previewer**, check it, and click **Approve**
5. **Page 3 (Rights & Pricing):** Worldwide rights, Amazon.com price from the table above.
   Leave Expanded Distribution **off**. It pays less and is slow.
6. Click **Publish your paperback**. Repeat for all four books.

Once a book is live, Amazon handles printing, Prime shipping, customer service and payments.
Royalties are paid monthly, about 60 days after the end of the month of the sale.

## Getting sales without spending money

- Post `output/<book>/preview-front-cover.png` with your Amazon link on Facebook, Instagram,
  Pinterest (search "stocking stuffer ideas"), and local community or parent groups.
- Text the link to family and friends. Early sales and honest reviews help Amazon rank the book.
- Amazon Ads cost money, so they're optional. Skip them to keep this zero-cost.

## Honest expectations

- **Publishing costs $0.** You only earn when a copy sells.
- **Sales aren't guaranteed.** New books start with no reviews, and Christmas is competitive.
  It's realistic to expect a handful of sales at first, not a flood. The books keep selling every
  holiday season (puzzle books sell year-round), so they can pay off over several Christmases.
- **Timing:** if a book goes live by about Dec 10–14, Prime buyers can still get it before Christmas.
- **Amazon's rules:** don't buy your own books to boost rank, and don't ask friends for fake reviews.

## Rebuilding / customizing

```bash
cd kdp-christmas-books/src
python3 build.py        # regenerates all 4 interiors, covers and previews
```
- Change the imprint name: `IMPRINT` in `src/common.py`
- Requires Python 3 with `reportlab` and `Pillow`, plus `pdftoppm` (poppler) for the previews.

## What's in the folders

```
output/
  1-large-print-christmas-word-search/   interior.pdf  cover.pdf  preview-*.png
  2-christmas-sudoku-large-print/        ...
  3-christmas-activity-book-kids-4-8/    ...
  4-family-christmas-memory-book/        ...
  build-summary.json                     page counts, spine widths, cover sizes
src/                                     generators (puzzles, art, covers)
LISTINGS.md                              copy-paste titles, descriptions, keywords, categories
```

All puzzles, illustrations and text are original. Generators verify that every sudoku has exactly
one solution and every word-search word appears exactly once.

Research sources:
[Medium: KDP niches in Q4](https://medium.com/write-a-catalyst/these-amazon-kdp-niches-make-the-most-money-in-q4-low-content-books-23d1fa1913c4),
[KDP Builder: seasonal niches](https://kdpbuilder.com/blog/seasonal-kdp-niches),
[Midas Tools: coloring niches 2026](https://www.midastools.co/blog/best-coloring-book-niches-kdp-2026),
[Amazon Best Sellers: Activity Books](https://www.amazon.com/gp/bestsellers/books/16926922011/ref=pd_zg_hrsr_books),
[Amazon Best Sellers: Puzzles](https://www.amazon.com/Best-Sellers-Puzzles/zgbs/books/4439),
[KDP: publishing timeline](https://kdp.amazon.com/en_US/help/topic/G202173620),
[KDP: printing cost](https://kdp.amazon.com/en_US/help/topic/G201834340),
[KDP: paperback royalty](https://kdp.amazon.com/en_US/help/topic/G201834330).
