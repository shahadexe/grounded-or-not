import re
from dataclasses import dataclass
from decimal import Decimal

STOPWORDS = set("""
a an the i we you your our their they it its to for of in on at by after is are
was were be been will may can could should must do does and or as with from
this that within between than more also yes got every e g how some get
for please e.g. i.e. etc. customer
""".split())

# Both sides of these equivalences collapse to the same wording.
ALIASES = {
    "send it back": "return", "send back": "return",
    "money back": "refund", "proof of purchase": "receipt",
    "purchase": "order", "buy": "order",
    "no charge": "free", "no cost": "free",
    "at no cost": "free", "go back": "issue", "arrive": "issue", "issued": "issue",
    "need to": "must", "required": "need",
    "can't": "cannot", "won't": "not", "isn't": "not", "aren't": "not",
    "cannot": "not", "non-refundable": "not refundable",
}
NEGATION = re.compile(r"\b(?:not|no|never|cannot|non-[\w-]+|final sale)\b")
NUMBER_WORDS = dict(zip(
    "one two three four five six seven eight nine ten eleven twelve thirty sixty".split(),
    (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 30, 60),
))
NUMBER = r"\d+(?:\.\d+)?"
UNIT = r"business days?|days?|hours?|percent\b|%"
QUANTITY = re.compile(
    rf"\$\s*(?P<money>{NUMBER})|(?<![$\w.])"
    rf"(?P<low>{NUMBER})(?:\s*(?:-|to\s+)\s*(?P<high>{NUMBER}))?"
    rf"\s*(?P<unit>{UNIT})(?!\w)"
)
BOUND = re.compile(r"\b(over|under|above|below|at least|at most|within|more than|less than)\s*$")
BOUND_KIND = {"above": "over", "below": "under", "more than": "over",
              "less than": "under", "within": "at most"}


@dataclass(frozen=True)
class Quantity:
    unit: str
    role: str
    low: Decimal
    high: Decimal
    label: str
    bound: str


def normalize(text: str) -> str:
    text = text.lower().replace("’", "'").replace("–", "-").replace("—", "-")
    text = re.sub(r"\b(?:you|we|they|it)'(?:ll|re|ve|s)\b", "", text)
    for phrase in sorted(ALIASES, key=len, reverse=True):
        text = re.sub(r"\b" + re.escape(phrase) + r"\b", ALIASES[phrase], text)
    return text


def number_text(text: str) -> str:
    text = re.sub(r"\b(" + "|".join(NUMBER_WORDS) + r")\b",
                  lambda m: str(NUMBER_WORDS[m[0]]), normalize(text))
    return re.sub(rf"\bbetween\s+({NUMBER})\s+and\s+({NUMBER})(?=\s*(?:{UNIT})(?!\w))",
                  r"\1-\2", text)


def quantities(text: str) -> list[Quantity]:
    text = number_text(text)
    result = []
    for match in QUANTITY.finditer(text):
        prefix = BOUND.search(text[:match.start()])
        bound = BOUND_KIND.get(prefix[1], prefix[1]) if prefix else ""
        label = f"{prefix[1]} {match[0]}" if prefix else match[0]
        if match["money"]:
            role = "threshold" if bound else "amount"
            value = Decimal(match["money"])
            result.append(Quantity("$", role, value, value, label, bound))
        else:
            unit = match["unit"].rstrip("s")
            unit = "%" if unit == "percent" else unit
            low = Decimal(match["low"])
            high = Decimal(match["high"] or low)
            result.append(Quantity(unit, "amount", low, high, label, bound if low == high else ""))
    return result


def stem(word: str) -> str:
    if word in {"unused", "packaging", "business", "days", "hours"} or word.startswith("non-"):
        return word
    if word.endswith("sses"):
        return word[:-2]
    for suffix in ("ing", "ed", "ly", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[:-len(suffix)]
    return word


def terms(text: str) -> set[str]:
    text = QUANTITY.sub(" ", number_text(text))
    return {stem(word) for word in re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text)
            if word not in STOPWORDS}


def negative(text: str) -> bool:
    return bool(NEGATION.search(normalize(text)))


def display_terms(claim: str, missing: set[str]) -> list[str]:
    labels = {}
    for word in re.findall(r"[\w]+(?:[-'’][\w]+)*", claim):
        for term in terms(word) & missing:
            labels.setdefault(term, word)
    return [labels.get(term, term) for term in sorted(missing)]
