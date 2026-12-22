"""Sort the free-text "reason for recall" of a food recall into one group.

The rules are tried in the order below and the first that matches wins, so a text that names both a germ and an
allergen ("milk powder used as an ingredient may contain Salmonella") counts as the germ. Examples with the expected
answer are in scripts/test_reasons.py; build.py runs them before it writes anything.
"""
import re

ALLERGEN = (r"\b(?:milk|dairy|whey|casein(?:ate)?s?|butter(?!nut)|lactose|cheeses?|eggs?|albumen|fish|anchov(?:y|ies)|whiting|bream|"
            r"shellfish|crustaceans?|shrimps?|crabs?|lobsters?|tree ?nuts?|nuts?|almonds?|walnuts?|pecans?|cashews?|"
            r"pistachios?|hazelnuts?|filberts?|macadamias?|pine ?nuts?|coconuts?|peanuts?|wheat|gluten|"
            r"soy(?:a|beans?)?|lecithin|sesame|tahini|allergens?|allergenic|allergic|allergy|allergies)\b")
VERB = r"(?:declar|list|disclos|identif|includ|reveal|stat(?:e|ing)|mention|indicat|appear|label)\w*"
# "undeclared milk", "label does not declare wheat", "failed to list soy", "missing allergen statement"
HIDDEN = (r"(?:\bun-?\s?decl\w*|\bundelared|\bundisclosed|\bunlisted|\bunlabell?ed|"
          rf"\b(?:not|n't|never)\s+(?:\w+\s+){{0,3}}?{VERB}|\bfail\w*\s+to\s+(?:\w+\s+){{0,2}}?{VERB}|"
          rf"\bwithout\s+(?:\w+\s+){{0,3}}?(?:declar|list|disclos|label|allergen)\w*|\bomit\w*|\bomission|"
          r"\bbut not\b|\bno\s+(?:\w+\s+){0,2}?(?:allergen|declaration)|\b(?:missing|lack\w*)\s+(?:\w+\s+){0,4}?(?:allergen|ingredient|declar|statement|label)\w*)")
# weaker wording: the wrong product in the pack, the wrong label, or traces of an allergen
MIXED = (r"(?:\bmis-?\s?(?:label|brand|pack)\w*|\bincorrect\w*|\bwrong\b|\binstead of\b|\bmistaken\w*|\binadvertent\w*|"
         r"\bcross[- ]?conta\w*|\ballergen\w*|\ballergic|\bcontain\w*|\bpresence of\b|\bcontaminat\w*|\bpositive|\bresidue)")

GERMS = "Other germs or spoilage"
RULES = [
    ("Listeria", r"listeri|l\.\s?mono|monocytogen"),
    ("Salmonella", r"sal+mon+el+a|samonella|salmonel"),
    (GERMS, r"\be\.?[\s-]?coli|escherichia|\bstec\b|botulin|botulism|hepatitis|\bhep a\b|cyclospora|norovirus|cronobact|"
     r"campylobacter|staphylo|bacillus|bacteri|microb|microorganism|(?<!candy )\bmou?lds?\b|\bmou?ldy|pathogen|coliform|vibrio|"
     r"\bfung|\bfeces|\bfecal|candida|giardia|parasit"),
    ("Undeclared allergen", (HIDDEN, ALLERGEN)),
    ("Foreign material", r"\bforeign\s+(?:\w+\s+)?(?:material|object|matter|substance|bod|particle|item|contamin|piece)\w*|extraneous|"
     r"(?<!heavy )\bmetal(?!s\b)|\bplastic(?!\s+(?:package|packaging|container|cup|bag|tray|bottle|squeeze|jar|clam|tub|film|wrap|hdpe))|\bplexiglas|\bvinyl|\bgloves?\b|\bblades?\b|\bwingnut|\bglass|\bwood(?:en)?\b|\brubber|\bstones?\b|\brocks?\b|\bfragments?|\bshards?|"
     r"\bsilicone|\binsects?|\brodent|\bfilth|\bhard (?:\w+ )?(?:material|object|piece)|\bbones?\b|\bwire\b|\bshavings|\bstainless"),
    # storage and hygiene faults that let germs grow, without naming one
    (GERMS, r"spoil|swollen|swelling|bloat|bulging|convex|decompos|pasteuriz|under-?\s?process|temperature|refrigerat|"
     r"insanitary|unsanitary|steril|yeast (?:and|count)|may contain yeast"),
    ("Undeclared dye or sulfite", r"sul(?:f|ph)it|sul(?:f|ph)ur diox|\bdyes?\b|\bcolou?r|\b(?:yellow|red|blue|green)\s*(?:no\.?|number|#|\d)|"
     r"tartrazine|carmoisine|\bfd\s?&\s?c\b|rhodamine|sudan"),
    ("Lead or other chemical", r"\blead\b(?!\s+(?:to|agency))|arsenic|cadmium|mercury|heavy metals?|pesticid|chloramphenicol|melamine|"
     r"patulin|aflatoxin|mycotoxin|ochratoxin|histamine|scombro|sanitizer|cleaning|chemical(?!s,)|cyanide|chlorpyrifos|cypermethrin|"
     r"2-chloro|ethylene oxide|antibiotic|pyrrolizidine|benzene|oleander|toxi[cn]"),
    ("Undeclared allergen", (MIXED, ALLERGEN)),
]
OTHER = "Other or not stated"
GROUPS = list(dict.fromkeys(g for g, _ in RULES)) + [OTHER]
_COMPILED = [(g, [re.compile(p, re.I) for p in (r if isinstance(r, tuple) else (r,))]) for g, r in RULES]


def group(text):
    """The group of one reason text: every pattern of a rule must be found; the first rule that matches wins."""
    for name, patterns in _COMPILED:
        if all(p.search(text or "") for p in patterns):
            return name
    return OTHER
