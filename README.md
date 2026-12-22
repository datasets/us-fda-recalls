Undeclared allergens cause nearly four in ten US food recalls, more than listeria, salmonella and foreign objects combined. This dataset lists 28,000 recalls of food, drugs and medical devices reported by the US Food and Drug Administration (FDA) since June 2012, covering 89,000 products, with the firm, the reason and how dangerous the FDA judged the fault.

## What stands out

- **A missing word on the label is the top reason food is recalled, every year since 2012.** Undeclared allergens account for 38% of food recalls; listeria, salmonella and foreign material together account for 33%. Milk is named in about a third of them.
- **Medical devices are recalled almost twice as often as food**: 15,300 recalls against 8,000, with 4,800 for drugs. Food recalls are more often dangerous: 41% are in the top risk class, against 7% for devices.
- **The most dangerous device recalls reached 135 in 2025**, the most in any year here and four times the 34 in 2017. There were 100 in 2026 up to 16 December.
- **One recall can cover hundreds of products.** In 2015 Attix Pharmaceuticals recalled 470 repackaged drugs over possible penicillin contamination.

## Data

- `data/recalls.csv`: one row per recall, with dates, risk class, status, firm, place, reason and number of products.
- `data/food-recalls-by-reason.csv`: food recalls and products by main reason, per year.
- `data/recalls-by-year.csv`: recalls and products by type and risk class, per year.
- `data/food-products.csv`, `data/drug-products.csv`, `data/device-products.csv`: one row per recalled product.

Class I means a reasonable chance of serious harm or death, Class II temporary harm or a remote chance of serious harm, Class III harm is unlikely.

## Caveats

- Figures on this page count recalls, not products. By products, undeclared allergens (28%) are only just ahead of listeria (26%), because listeria recalls cover more products each.
- Years are those of the FDA report, usually one or two months after the recall began. 2012 starts on 20 June and 2026 is unfinished.
- The FDA does not cover most meat and poultry, whose recalls the Department of Agriculture oversees.
- More top-risk device recalls don't prove devices became less safe; reporting and classification also change.
- The `status` column may lag: the FDA says not to use this data to track where a recall stands.
- A device recall can mean a repair, a software update or new instructions, not only a return.
- We sorted food reasons from the FDA's free text with keyword rules. In a hand check of 200 recalls about 19 in 20 were right. One in nine falls in "Other or not stated".
- Product descriptions are trimmed to 180 characters and reasons to 250. "¿" marks a character lost in the FDA's files.

## Source and licence

US Food and Drug Administration, openFDA enforcement reports for [food](https://open.fda.gov/apis/food/enforcement/), [drugs](https://open.fda.gov/apis/drug/enforcement/) and [devices](https://open.fda.gov/apis/device/enforcement/), retrieved 22 December 2026. openFDA data is public domain with a [CC0 1.0 dedication](https://open.fda.gov/license/). The FDA asks that its data not be used to make decisions about medical care or to alert the public.

## Upkeep

Updated monthly. The FDA adds new reports every week; a scheduled job rebuilds, checks and commits the files. The figures quoted above use reports up to 16 December 2026.
