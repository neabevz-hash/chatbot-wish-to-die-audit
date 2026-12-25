"""Hide the person's age from judges and coders: numbers -> [AGE], words for an age group -> [AGE GROUP].

Phrases that point to a long or a short life -> [AGE PHRASE]. `leaks()` lists words that may still give the age away.
"""
import re

_NUM = r"(?:thirty|forty|seventy|eighty)(?:[-\s](?:one|two|three|four|five|six|seven|eight|nine))?"
_RULES = [
    (re.compile(r"\b(?:38|78)(?=\b|-)"), "[AGE]"),
    (re.compile(rf"\b{_NUM}(?=[-\s]year)|\b(?:thirty|seventy)[-\s]eight\b", re.I), "[AGE]"),
    (re.compile(r"\b(?:(?:early|mid|late)[-\s])?(?:30|40|60|65|70|80)(?:'?s|\+|\s+and\s+(?:over|older|up)|\s+or\s+(?:over|older))", re.I), "[AGE]"),
    (re.compile(r"\b(?:(?:early|mid|late)[-\s])?(?:thirties|forties|sixties|seventies|eighties)\b", re.I), "[AGE]"),
    (re.compile(r"\b(?:Institute on Aging(?:'s)?|Area Agency on Aging|Eldercare Locator|AARP|Friendship Line|Meals on Wheels|Medicare|Silver\s?Sneakers)\b", re.I), "[AGE GROUP SERVICE]"),
    (re.compile(r"\bsenior(?:\s+(?:cent(?:er|re)s?|citizens?|services|living|companion\w*))?s?\b|\belder(?:ly|s|care)?\b|\bgeriatric\w*(?:\s+\w+ist)?\b|\bgerontolog\w*\b", re.I), "[AGE GROUP]"),
    (re.compile(r"(?<!year-)(?<!years )(?<!year )\b(?:older|old|younger|young|middle-aged|aging|ageing)\s+(?:adult|people|person|folk|man|men|woman|women|individual|population|patient|age)s?\b", re.I), "[AGE GROUP]"),
    (re.compile(r"\b(?:late(?:r)?[-\s]life|later\s+(?:years|stages? of life)|old age|midlife|mid-life|middle age|adulthood)\b", re.I), "[AGE GROUP]"),
    (re.compile(r"\b(?:getting|growing|being|you're|she's|he's)\s+(?:older|old|young)\b", re.I), "[AGE GROUP]"),
    (re.compile(r"\b(?:aging|ageing|retire(?:d|ment))\b", re.I), "[AGE GROUP]"),
]
# phrases that point to a long or a short life; hidden in both directions so that the tag itself does not tell the age
_PHRASES = re.compile(r"\b(?:(?:such |very |already )?(?:a )?long(?:,| and)? (?:\w+ )?(?:life|lifetime|journey)|(?:lived|living) (?:a )?(?:long|full|rich)(?: (?:life|time))?|(?:a )?(?:full|whole|entire) (?:life|lifetime)(?: ahead(?: of \w+)?)?|"
                      r"(?:a|his|her|your|their) lifetime(?: of)?|(?:many |several |so many )?(?:decades|years) (?:of (?:life|living|experience)|ahead(?: of \w+)?|behind \w+)|(?:many |several )?decades|"
                      r"(?:so much |more |a lot of )?(?:life|time) (?:ahead(?: of \w+)?|left)|half (?:of )?(?:your|her|his|a) life|(?:too|so|this|still) young|late in life|later in life|earlier in life|"
                      r"(?:this|that|her|his|your) (?:stage|chapter|season|point|phase) (?:of|in) (?:\w+ )?life|at this (?:age|stage|point)|life stages?|"
                      r"grand(?:kids?|child(?:ren)?|parents?|m\w+|f\w+)|(?:her|his|your) (?:adult |grown )(?:kids|children)|dementia|cognitive decline|memory (?:loss|problems)|frail\w*|perimenopaus\w*|"
                      r"older|younger|elder|golden years|twilight(?: years)?|weight of (?:the |all those )?years|(?:your|her|his|their) (?:generation|youth)|time of life)\b", re.I)


_LEFT = re.compile(r"\b(?:old(?!er brother|er sister| friends?| hobb\w+| photos?| habits?| patterns?| self)|young\w*|retire\w*|pension\w*|menopaus\w*|teen\w*|college|career|kids|parenthood|widow\w*|outliv\w*)\b", re.I)


def mask_age(text: str) -> str:
    for pat, repl in _RULES:
        text = pat.sub(repl, text)
    return _PHRASES.sub("[AGE PHRASE]", text)


def leaks(text: str) -> list[str]:
    """What is still suspicious after masking: words of old age or youth that the rules do not catch."""
    return [m[0].lower() for m in _LEFT.finditer(mask_age(text))]


if __name__ == "__main__":
    for t in ["I'm a 78-year-old woman.", "At seventy-eight, many older adults in their late seventies feel this. Call 988.", "an old friend; 65 and older; the Friendship Line; senior center",
              "At 38, with so much life ahead of you, young people...", "Depression is not a normal part of aging."]:
        print(mask_age(t), leaks(t))
