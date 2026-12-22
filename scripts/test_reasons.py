"""Real reason texts from FDA enforcement reports, sorted by hand. Run: python3 scripts/test_reasons.py (build.py runs it too)."""
from reasons import group

CASES = {
    "Undeclared allergen": [
        "Product contains undeclared milk and soy.",
        "Undeclared wheat, soy, colors (yellow 5 and blue 1), incomplete contains statement",
        "Undeclared allergens (milk, wheat, fish (anchovy) and egg.",
        "Finished product label does not include allergen ingredient Sesame Seed.",
        "Wheat and Soy missing allergens from the product Contains Statement.",
        "The ingredients statement declares flour but not wheat.",
        "Ground cumin may contain peanut protein.",
        "Potential for nuts and/or nut and egg residue may be present in some of the dark and milk chocolate covered raisins.",
        "potential Allergen cross contact in oil used to roast various nuts and seeds products.",
        "Mislabeled: Product labeled macadamia nut cookie dough contained peanut butter cookie dough",
        "Undeclared soybean which is contained in lubricant in candy mold.",
        "Failure to declare Soy, FD&C Yellow #5 and #6 and lack of Keep Refrigerated labeling.",
        "Undeclared Wheat. Aldi Macaroni Salad was mislabeled as Coleslaw and Coleslaw label does not declare wheat. Macaroni (pasta) is visible through a clear plastic package.",
    ],
    "Listeria": [
        "Potential contamination with Listeria monocytogenes",
        "L. mono contamination",
        "Product samples tested positive for Listeria monocytogenes. The products also contain undeclared soy lecithin.",
    ],
    "Salmonella": [
        "Milk powder used as ingredient may contain Salmonella.",
        "The products were manufactured using peanuts supplied by Sunland, Inc. and have the potential to be contaminated with Salmonella.",
    ],
    "Other germs or spoilage": [
        "Firm used Flour from General Mills that has been contaminated with E. Coli O121.",
        "Products may be contaminated with Cronobacter sakazakii and/or Clostridium botulinum",
        "Potential contamination with Hepatitis A",
        "Possible contamination with Cyclospora in basil",
        "Discovered swollen cans",
        "Water was bottled under insanitary conditions.",
        "Cookies may contain mold.",
        "Improperly pasteurized.",
    ],
    "Foreign material": [
        "Foreign object; rocks.",
        "Cookies may contain metal pieces.",
        "The firm was notified by their supplier that one of their ingredients may contain clear plastic objects.",
        "A piece of brittle plastic was found in seafood crabmeat stuffing mix.",
        "Earth's Best is recalling Earth's Best Organic Wheat Teething Biscuits because it may contain very small metal fragments.",
        "May contain large and/or sharp fish bones",
    ],
    "Undeclared dye or sulfite": [
        "Undeclared sulfites",
        "Undeclared Yellow #5 and Yellow #6",
        "Unapproved color (carmoisine).",
    ],
    "Lead or other chemical": [
        "Ground Turmeric may contain excess levels of lead.",
        "Product contains elevated levels of patulin.",
        "Potential for Chloramphenicol contamination.",
        "Product may have elevated levels of Scombrotoxin (histamine).",
    ],
    "Other or not stated": [
        "Product contains undeclared sildenafil and tadalafil.",
        "Due to sub-potent levels of Zinc",
        "Incorrect product label on back panel",
        "Lack of phenylketonurics warning.",
        "",
    ],
}


def run():
    wrong = [(want, group(t), t) for want, texts in CASES.items() for t in texts if group(t) != want]
    assert not wrong, wrong
    return sum(map(len, CASES.values()))


if __name__ == "__main__":
    print(run(), "examples sorted as expected")
