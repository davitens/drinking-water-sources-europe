"""Type each PRVK card from the words of its current-state text, sentence by sentence.

Sentences about the past, plans, standby or emergency supply, and negated ones, are skipped. Sentences about household
or other private wells are kept apart: they say where people without the public supply get water, not what the public
supply uses. A sentence names an intake of the public supply when it holds one of the GW or SW words. A card takes a
kind only when every intake it names is of that kind; one that names none is matched against the group systems in
systems.csv (each with its own source).
"""
import re

GW = [r"\bvrt", r"\bstud(n|án)", r"\bpramen", r"jímac\w* územ", r"\bjímán\w* podzemn", r"podzemn\w* vod", r"\bjímk",
      r"jímac\w* zářez", r"artézsk", r"artésk", r"\bzářez", r"podzemn\w* zdroj"]
SW = [r"povrchov\w* vod", r"povrchov\w* zdroj", r"vodárensk\w* nádrž", r"údolní nádrž", r"vodní nádrž[ei]? [A-ZČŘŠŽ]",
      r"\bVN [A-ZČŘŠŽ]", r"z přehrad", r"odběr\w* z (řeky|toku|nádrže|přehrad)", r"z řeky", r"z toku",
      r"uměl\w* infiltrac", r"infiltrac\w* povrch"]
SKIP = [r"\bdříve\b", r"\bpůvodn", r"do té doby", r"do roku \d{4}", r"\bnevyužív", r"\bodstaven", r"\bzrušen", r"\bnouzov",
        r"\bzáložn", r"\brezerv", r"\bnavrh", r"\bnávrh", r"\bpláno?v", r"\bv případě (nedostatku|potřeby|poruchy|havárie)",
        r"\bbude\b", r"\bbudou\b", r"\bvýhledov", r"\buvažuje", r"\bvyřazen", r"\bpožár", r"\bodpadn", r"\bkanaliz",
        r"\bnejsou\b", r"\bnení\b", r"\bnemá\b", r"\bnebyl", r"\bžádn", r"\bužitkov", r"\bkvalit", r"\bjakost", r"\bvydatnost",
        r"\bmnožství vody", r"\bochrann\w* pásm", r"\bv případě\b", r"průmysl", r"\bv letech 1[89]\d\d",
        r"\bv roce 1[89]\d\d", r"\bod roku 1[89]\d\d", r"\bdo roku 1[89]\d\d"]
HH = [r"domovní\w* studn", r"\bve studních\b", r"\bve studnách\b", r"individuáln", r"\bobecní\w* studn", r"vlastní\w* studn",
      r"soukrom\w* studn", r"domovní\w* zdroj", r"vlastní\w* zdroj\w* vody", r"z vlastních studní"]
NO_PUBLIC = [r"(není|nejsou)\b[^.]{0,60}\bvodovod", r"nemá\b[^.]{0,40}\bvodovod", r"bez (veřejného )?vodovodu",
             r"(není|nejsou)\b[^.]{0,40}zásoben\w* (pitnou vodou )?z (veřejného )?vodovodu",
             r"(zásob\w+|zásobování)[^.]{0,60}(individuáln|domovními studnami|z domovních studní|vlastních studní)"]


def sentences(t):
    return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-ZČŘŠŽÚŮĚÍÁÉÝ])", t) if s.strip()]


def kinds(text):
    """-> (set of public-supply intake kinds, evidence [(kind, sentence)], household-wells flag, no-public-supply flag)."""
    found, ev = set(), []
    hh = any(re.search(p, text, re.I) for p in HH)
    no_public = any(re.search(p, text, re.I) for p in NO_PUBLIC)
    for s in sentences(text):
        if any(re.search(p, s, re.I) for p in SKIP + HH):
            continue
        for k, pats in (("Groundwater", GW), ("Surface water", SW)):
            if any(re.search(p, s, re.I if k == "Groundwater" else 0) for p in pats):
                found.add(k); ev.append((k, s))
    return found, ev, hh, no_public
