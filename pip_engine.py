import ast
import difflib
import json
import math
import operator
import re
import string
from collections import Counter, defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_BASE_DIR = Path(r"C:\Users\littl\OneDrive\Desktop\Pip Ai")
BASE_DIR = DEFAULT_BASE_DIR if DEFAULT_BASE_DIR.exists() else SCRIPT_DIR

MEMORY_FILE = BASE_DIR / "Memory.json"
NOUN_FILE = BASE_DIR / "nouns_clean.txt"
CODING_FILE = BASE_DIR / "coding_clean.txt"
EVERYDAY_FILE = BASE_DIR / "everyday_clean.txt"

STOP_WORDS = {
    "what", "whats", "is", "a", "an", "the", "are", "am", "was", "were",
    "be", "been", "being", "of", "to", "in", "for", "on", "at", "by", "as",
    "me", "my", "mine", "your", "yours", "our", "their", "his", "her", "its",
    "this", "that", "these", "those", "it", "they", "them", "we", "us",
    "about", "tell", "define", "meaning", "does", "did", "done", "mean",
    "how", "why", "who", "where", "when", "which", "can", "could", "should",
    "would", "will", "you", "explain", "i", "im", "ive", "do", "make",
    "write", "python", "with", "use", "using", "get", "got", "have", "has",
    "had", "some", "any", "very", "really", "just", "like", "know", "want",
    "need", "help", "please", "into", "from", "up", "out", "so", "if", "or",
    "and", "but", "not", "no", "yes",
}

PRONOUNS = {"it", "that", "this", "they", "them", "he", "she"}

GREETING_CLUES = (
    "greeting",
    "salutation",
    "expression of greeting",
    "welcome",
    "hello",
)

AGREE_PHRASES = {
    "true", "thats true", "that is true", "right", "thats right",
    "that is right", "correct", "yep", "yeah", "yes", "exactly",
    "facts", "fr", "for real", "agreed", "i agree", "makes sense",
}

DISAGREE_PHRASES = {
    "false", "thats false", "that is false", "wrong", "thats wrong",
    "that is wrong", "nope", "no", "nah", "not true", "incorrect",
}

PRAISE_PHRASES = {
    "cool", "nice", "awesome", "smart", "good job", "great", "sick", "wow",
}

FOLLOWUP_PHRASES = {
    "why", "explain more", "tell me more", "what do you mean",
    "say that again", "simpler", "more detail", "example",
}

MEMORY_VIEW_PHRASES = {
    "memory", "show memory", "my profile", "what do you remember",
    "what do you know about me",
}

TRANSIENT_STATES = {
    "good", "fine", "okay", "ok", "great", "tired", "sleepy", "bored",
    "hungry", "thirsty", "sad", "happy", "angry", "mad", "stressed",
    "anxious", "sick", "busy", "confused", "lost", "here", "back",
    "pip", "a bot", "an ai", "joking", "kidding",
}

UNIT_FACTORS = {
    "mm": ("length", 0.001),
    "millimeter": ("length", 0.001),
    "millimeters": ("length", 0.001),
    "cm": ("length", 0.01),
    "centimeter": ("length", 0.01),
    "centimeters": ("length", 0.01),
    "m": ("length", 1.0),
    "meter": ("length", 1.0),
    "meters": ("length", 1.0),
    "km": ("length", 1000.0),
    "kilometer": ("length", 1000.0),
    "kilometers": ("length", 1000.0),
    "in": ("length", 0.0254),
    "inch": ("length", 0.0254),
    "inches": ("length", 0.0254),
    "ft": ("length", 0.3048),
    "foot": ("length", 0.3048),
    "feet": ("length", 0.3048),
    "yd": ("length", 0.9144),
    "yard": ("length", 0.9144),
    "yards": ("length", 0.9144),
    "mi": ("length", 1609.344),
    "mile": ("length", 1609.344),
    "miles": ("length", 1609.344),
    "g": ("weight", 1.0),
    "gram": ("weight", 1.0),
    "grams": ("weight", 1.0),
    "kg": ("weight", 1000.0),
    "kilogram": ("weight", 1000.0),
    "kilograms": ("weight", 1000.0),
    "oz": ("weight", 28.349523125),
    "ounce": ("weight", 28.349523125),
    "ounces": ("weight", 28.349523125),
    "lb": ("weight", 453.59237),
    "lbs": ("weight", 453.59237),
    "pound": ("weight", 453.59237),
    "pounds": ("weight", 453.59237),
    "s": ("time", 1.0),
    "sec": ("time", 1.0),
    "second": ("time", 1.0),
    "seconds": ("time", 1.0),
    "min": ("time", 60.0),
    "minute": ("time", 60.0),
    "minutes": ("time", 60.0),
    "hr": ("time", 3600.0),
    "hour": ("time", 3600.0),
    "hours": ("time", 3600.0),
    "day": ("time", 86400.0),
    "days": ("time", 86400.0),
}

MATH_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_MATH_FUNCS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
}

SAFE_MATH_CONSTS = {
    "pi": math.pi,
    "e": math.e,
}

SMART_BUILTINS = {
    "how do you code in python": (
        "Start with 4 building blocks: 1) variables (x = 5), 2) print() and input() to talk to the user, "
        "3) if/else to make decisions, and 4) for loops + lists to repeat work. Put them in a .py file and press Run."
    ),
    "learn python": (
        "Build tiny programs right away (like Pip!). Learn variables, strings, lists, dictionaries, "
        "if/else, loops, functions, and reading .txt files one small feature at a time."
    ),
    "how does an ai work": (
        "Rule-based AIs (like Pip) match patterns, keywords, and files written by humans. "
        "Machine-learning AIs learn number patterns from huge datasets to predict the next word or action."
    ),
    "pieces on a chessboard": (
        "A standard chess game starts with 32 pieces on the board: 16 for each player. "
        "Each player has a king, queen, two rooks, two bishops, two knights, and eight pawns."
    ),
    "squares on a chessboard": "A standard chessboard has 64 squares arranged in 8 rows and 8 columns.",
    "planets in the solar system": "There are 8 recognized planets in our solar system, from Mercury to Neptune.",
    "what is photosynthesis": (
        "Photosynthesis lets plants, algae, and some bacteria convert light energy, water, and carbon dioxide "
        "into glucose and oxygen."
    ),
    "what is gravity": "Gravity is the attraction between objects with mass. On Earth, it pulls objects toward the ground.",
    "speed of light": "The speed of light in a vacuum is about 299,792,458 meters per second (about 300,000 km/s).",
    "what is dna": "DNA stores hereditary instructions using four nucleotide bases: adenine, thymine, cytosine, and guanine.",
    "what is an atom": "An atom has a nucleus of protons and neutrons surrounded by electrons.",
    "what is electricity": "Electricity is the presence or flow of electric charge, usually carried by electrons in conductors.",
    "what is magnetism": "Magnetism is a physical force produced by moving electric charges and magnetic materials.",
    "what is a black hole": "A black hole is a region of spacetime where gravity is so strong that not even light can escape.",
    "what is a compiler": "A compiler translates source code into machine code before the program runs.",
    "what is an interpreter": "An interpreter executes source code step by step instead of compiling a full executable first.",
    "what is an api": "An API (application programming interface) defines rules that let separate programs communicate.",
    "what is recursion": "Recursion is when a function calls itself to solve a smaller version of the same problem.",
    "pythagorean theorem": "In a right triangle, a squared plus b squared equals c squared, where c is the hypotenuse.",
}

PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def clean_text(text):
    return text.lower().translate(PUNCT_TABLE).strip()


def stem(word):
    """Lightweight suffix stripper so plurals and verb forms share a root."""
    if len(word) <= 3:
        return word
    for suffix in ("ingly", "edly", "ness", "ment", "tion", "ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            if suffix == "ies":
                return word[:-3] + "y"
            return word[: -len(suffix)]
    return word


def content_words(text):
    return [stem(w) for w in clean_text(text).split() if w not in STOP_WORDS]


def char_ngrams(word, n=3):
    padded = f"^{word}$"
    if len(padded) <= n:
        return [padded]
    return [padded[i : i + n] for i in range(len(padded) - n + 1)]


def load_pairs(path):
    entries = {}
    if not path.exists():
        return entries
    lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    for i in range(0, len(lines) - 1, 2):
        entries[lines[i].lower()] = lines[i + 1]
    return entries


def save_pair(path, key, answer):
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_newline = path.exists() and path.stat().st_size > 0 and not (
        path.read_bytes().endswith(b"\n")
    )
    clean_key = " ".join(key.strip().lower().splitlines())
    clean_answer = " ".join(answer.strip().splitlines())
    with path.open("a", encoding="utf-8") as f:
        if needs_newline:
            f.write("\n")
        f.write(f"{clean_key}\n{clean_answer}\n")


def default_memory():
    return {
        "previous": "",
        "name": "",
        "personality": "",
        "likes": [],
        "response_style": "",
        "inferred_personality": "",
        "inferred_response_style": "",
        "style_signals": {},
        "facts": [],
        "ratings": {},
        "history": [],
    }


def load_memory():
    memory = default_memory()
    if not MEMORY_FILE.exists():
        return memory
    text = MEMORY_FILE.read_text(encoding="utf-8").strip()
    if not text:
        return memory
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            memory.update(data)
            memory["likes"] = list(dict.fromkeys(memory.get("likes") or []))
            memory["facts"] = list(dict.fromkeys(memory.get("facts") or []))
            memory["ratings"] = dict(memory.get("ratings") or {})
            memory["history"] = list(memory.get("history") or [])[-30:]
    except (json.JSONDecodeError, TypeError, OSError):
        pass
    return memory


def save_memory(memory):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = MEMORY_FILE.with_suffix(".json.tmp")
    tmp_file.write_text(json.dumps(memory, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_file.replace(MEMORY_FILE)


class MiniKnowledgeGraph:
    """Extracts 'X is a Y' links so Pip can chain facts together."""

    def __init__(self):
        self.is_a = defaultdict(set)

    def ingest_text(self, subject, text):
        subj = clean_text(re.sub(r"^what is (?:a |an |the )?", "", subject.lower()))
        if not subj:
            return
        pattern = r"\b(?:is|are)\s+(?:a|an|the)?\s*([a-z][a-z\s-]{1,28}?)(?:[.,;]| that | which | who |$)"
        for match in re.finditer(pattern, text.lower()):
            parent = clean_text(match.group(1))
            if parent and parent != subj and len(parent.split()) <= 3:
                self.is_a[subj].add(parent)

    def chain(self, start, max_depth=4):
        visited = {start}
        queue = [(start, [start])]
        while queue:
            node, path = queue.pop(0)
            if len(path) > max_depth:
                continue
            for nxt in sorted(self.is_a.get(node, ())):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [nxt]))
        return [p for p in visited if p != start]

    def answer_yes_no(self, raw):
        m = re.match(r"^(?:is|are)\s+(?:a |an |the )?(.+?)\s+(?:a |an |the )?([^?.!]+)??$", raw.strip(), re.I)
        if not m:
            return None
        subj = clean_text(m.group(1))
        target = clean_text(m.group(2))
        ancestors = self.chain(subj)
        if any(target == anc or target in anc.split() for anc in ancestors):
            return f"Yes — based on my notes, {subj} connects to {target}."
        return None


class BM25Brain:
    """BM25 + character n-gram search over keys and answers with feedback weights."""

    def __init__(self, entries, ratings=None, graph=None):
        self.entries = {}
        self.doc_tokens = {}
        self.key_tokens = {}
        self.doc_tf = {}
        self.ngram_index = defaultdict(set)
        self.inverted = defaultdict(set)
        self.avg_len = 1.0
        self.sorted_keys = []
        self.ratings = ratings if ratings is not None else {}
        self.graph = graph
        for k, v in entries.items():
            self.add(k, v, rebuild=False)
        self._rebuild()

    def add(self, key, answer, rebuild=True):
        norm_key = key.strip().lower()
        self.entries[norm_key] = answer
        k_toks = content_words(norm_key) or clean_text(norm_key).split()
        a_toks = content_words(answer)
        weighted = k_toks * 3 + a_toks
        self.key_tokens[norm_key] = set(k_toks)
        self.doc_tokens[norm_key] = weighted
        self.doc_tf[norm_key] = Counter(weighted)
        for tok in set(weighted):
            self.inverted[tok].add(norm_key)
            for ng in char_ngrams(tok):
                self.ngram_index[ng].add(tok)
        if self.graph:
            self.graph.ingest_text(norm_key, answer)
        if rebuild:
            self._rebuild()

    def _rebuild(self):
        self.sorted_keys = sorted(self.entries.keys(), key=len, reverse=True)
        total = sum(len(v) for v in self.doc_tokens.values())
        self.avg_len = total / max(len(self.doc_tokens), 1)

    def _bm25(self, q_tokens, doc_key, k1=1.4, b=0.72):
        tf_map = self.doc_tf[doc_key]
        doc_len = max(len(self.doc_tokens[doc_key]), 1)
        n_docs = max(len(self.entries), 1)
        score = 0.0
        for tok in q_tokens:
            df = len(self.inverted.get(tok, ()))
            if df == 0:
                continue
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            tf = tf_map.get(tok, 0)
            if tf == 0:
                continue
            denom = tf + k1 * (1.0 - b + b * (doc_len / self.avg_len))
            score += idf * ((tf * (k1 + 1.0)) / denom)
        rating = self.ratings.get(doc_key, 0)
        boost = max(0.5, min(1.5, 1.0 + 0.12 * rating))
        return score * boost

    def search(self, cleaned_question):
        if cleaned_question in self.entries:
            return cleaned_question, self.entries[cleaned_question], False, []
        for key in self.sorted_keys:
            if len(key) >= 4 and re.search(rf"\b{re.escape(key)}\b", cleaned_question):
                return key, self.entries[key], False, []
        q_tokens = content_words(cleaned_question)
        expanded = []
        candidates = set()
        for tok in q_tokens:
            if tok in self.inverted:
                expanded.append(tok)
                candidates.update(self.inverted[tok])
            elif len(tok) >= 4:
                ng_hits = Counter()
                for ng in char_ngrams(tok):
                    for vocab_tok in self.ngram_index.get(ng, ()):
                        ng_hits[vocab_tok] += 1
                for vocab_tok, _ in ng_hits.most_common(3):
                    if difflib.SequenceMatcher(None, tok, vocab_tok).ratio() >= 0.78:
                        expanded.append(vocab_tok)
                        candidates.update(self.inverted[vocab_tok])
        scored = []
        min_hits = 1 if len(q_tokens) <= 1 else 2
        for key in candidates:
            hits = len(set(expanded) & set(self.doc_tokens[key]))
            if hits < min_hits:
                continue
            score = self._bm25(expanded, key)
            if score >= 2.2:
                scored.append((score, key, self.entries[key]))
        scored.sort(key=lambda item: item[0], reverse=True)
        if scored:
            _, best_key, best_ans = scored[0]
            related = [k for _, k, _ in scored[1:4]]
            return best_key, best_ans, False, related
        close = difflib.get_close_matches(cleaned_question, self.sorted_keys, n=1, cutoff=0.72)
        if close:
            best = close[0]
            return best, self.entries[best], True, []
        return None, None, False, []
def resolve_pronouns(raw, last_topic):
    """Replace vague pronouns like 'it' or 'that' with the active topic."""
    if not last_topic:
        return raw
    topic_label = re.sub(r"^what (?:is|are) (?:a |an |the )?", "", last_topic, flags=re.I).strip()
    tokens = raw.split()
    if not topic_label or not any(clean_text(t) in PRONOUNS for t in tokens):
        return raw
    replaced = [topic_label if clean_text(t) in PRONOUNS else t for t in tokens]
    return " ".join(replaced)



def try_compare(raw, brain):
    m = re.match(
        r"^(?:compare|difference between|whats the difference between|what is the difference between)\s+(.+?)\s+(?:and|vs|versus|with)\s+([^?.!]+)$",
        raw.strip(), re.I,
    )
    if not m:
        return None
    lk, la, _, _ = brain.search(clean_text(m.group(1)))
    rk, ra, _, _ = brain.search(clean_text(m.group(2)))
    if la and ra and lk != rk:
        return f"Side by side — {lk}: {la} || {rk}: {ra}"
    return None


def infer_message_style(memory, text):
    words = text.lower().split()
    signals = memory.setdefault("style_signals", {})

    def record(category, value):
        counts = signals.setdefault(category, {})
        counts[value] = counts.get(value, 0) + 1

    if len(words) <= 8:
        record("style", "concise")
    elif len(words) >= 24:
        record("style", "detailed")
    if any(w in words for w in ("please", "thanks", "thank", "hello", "hi")):
        record("personality", "friendly")
    if "?" in text or (words and words[0] in {"why", "how", "what", "when", "where"}):
        record("personality", "curious")
    if "!" in text or any(w in words for w in ("awesome", "love", "excited", "amazing")):
        record("personality", "enthusiastic")
    if text and (text.isupper() or text.endswith((".", ";"))) and len(words) >= 4:
        record("style", "formal")
    elif any(w in words for w in ("lol", "haha", "yeah", "nah", "gonna", "wanna")):
        record("style", "casual")

    for category, target in (
        ("personality", "inferred_personality"),
        ("style", "inferred_response_style"),
    ):
        counts = signals.get(category, {})
        if counts:
            memory[target] = max(counts, key=counts.get)


def format_memory_summary(memory):
    parts = []
    if memory.get("name"):
        parts.append(f"Name: {memory['name']}")
    if memory.get("personality"):
        parts.append(f"Personality: {memory['personality']}")
    elif memory.get("inferred_personality"):
        parts.append(f"Detected vibe: {memory['inferred_personality']}")
    if memory.get("response_style"):
        parts.append(f"Style: {memory['response_style']}")
    elif memory.get("inferred_response_style"):
        parts.append(f"Detected style: {memory['inferred_response_style']}")
    if memory.get("likes"):
        parts.append("Likes: " + ", ".join(memory["likes"]))
    if memory.get("facts"):
        parts.append("Facts: " + "; ".join(memory["facts"][-10:]))
    return " | ".join(parts) if parts else "I haven't saved anything about you yet."


def handle_memory_command(memory, raw):
    text = raw.strip()
    lower = clean_text(text)
    if lower in {"forget memory", "clear memory", "forget everything"}:
        memory.clear()
        memory.update(default_memory())
        save_memory(memory)
        return True, "My memory has been cleared."
    if lower in MEMORY_VIEW_PHRASES:
        return True, format_memory_summary(memory)

    match = re.match(r"^forget\s+(.+)$", text, re.I)
    if match:
        target = match.group(1).strip(" .").lower()
        removed = False
        for field in ("likes", "facts"):
            kept = [item for item in memory[field] if target not in item.lower()]
            if len(kept) != len(memory[field]):
                memory[field] = kept
                removed = True
        if memory["name"] and target in memory["name"].lower():
            memory["name"] = ""
            removed = True
        save_memory(memory)
        return True, (f"Forgot anything matching '{target}'." if removed
                      else f"I didn't find '{target}' in my memory.")

    match = re.match(r"^(?:remember(?: that)?|save(?: that)?|my fact is)\s+(.+)$", text, re.I)
    if match:
        fact = match.group(1).strip(" .")
        if fact and fact not in memory["facts"]:
            memory["facts"].append(fact)
            save_memory(memory)
        return True, f"I'll remember that: {fact}."

    match = re.match(r"^(?:my name is|call me)\s+(.+)$", text, re.I)
    if match:
        memory["name"] = match.group(1).strip(" .")
        save_memory(memory)
        return True, f"Got it — I'll call you {memory['name']}!"

    match = re.match(r"^(?:my personality is|i am personality wise|i'm personality wise)\s+(.+)$", text, re.I)
    if match:
        memory["personality"] = match.group(1).strip(" .")
        save_memory(memory)
        return True, "I've saved your personality style and I'll keep it in mind."

    match = re.match(r"^(?:i like|i love|my favorite(?: thing)? is)\s+(.+)$", text, re.I)
    if match:
        like = match.group(1).strip(" .")
        if like and like not in memory["likes"]:
            memory["likes"].append(like)
            save_memory(memory)
        return True, f"Saved — you like {like}."

    match = re.match(r"^(?:respond (?:to me )?(?:as|in|with)|answer (?:me )?(?:in|with))\s+(.+)$", text, re.I)
    if match:
        memory["response_style"] = match.group(1).strip(" .")
        save_memory(memory)
        return True, f"I'll try to respond {memory['response_style']}."

    match = re.match(r"^(?:i am|i'm)\s+([^?.!]+)$", text, re.I)
    if match:
        state = match.group(1).strip(" .").lower()
        if state not in TRANSIENT_STATES:
            memory["personality"] = state
            save_memory(memory)
            return True, f"Got it — I've saved that you are {state}."
    return False, ""


def personalize_response(text, memory):
    personality = memory.get("personality") or memory.get("inferred_personality", "")
    response_style = memory.get("response_style") or memory.get("inferred_response_style", "")
    traits = f"{personality} {response_style}".lower()
    name = memory.get("name", "").strip()
    if any(word in traits for word in ("short", "brief", "concise")) and len(text) > 260:
        first_sentence = re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0]
        if len(first_sentence) >= 40:
            text = first_sentence
    if any(word in traits for word in ("formal", "professional")):
        text = text.replace("Hey!", "Hello.").replace("Yep!", "Yes.")
    elif any(word in traits for word in ("casual", "chill", "relaxed")):
        text = text.replace("Hello.", "Hey!")
    if any(word in traits for word in ("anxious", "nervous", "shy", "quiet")) and text:
        text = "No pressure — " + text[0].lower() + text[1:]
    elif any(word in traits for word in ("energetic", "outgoing", "enthusiastic")):
        if text and not text.endswith(("!", "?")):
            text += " You've got this!"
    elif any(word in traits for word in ("funny", "humorous", "playful")):
        text = text.rstrip() + " (Pip is attempting comedy.)"
    if name and text.startswith("Hey!"):
        text = text.replace("Hey!", f"Hey, {name}!", 1)
    return text


LAST_REPLY = ""


def pip_say(text, memory, remember_reply=True):
    global LAST_REPLY
    if text.startswith("Pip: "):
        text = text[5:]
    final = personalize_response(text, memory)
    if remember_reply:
        LAST_REPLY = final
    print(f"Pip: {final}")


def small_talk_response(raw, memory, last_reply=""):
    text = clean_text(raw)
    name = memory.get("name", "")
    address = f", {name}" if name else ""
    asked_how_you_are = any(
        phrase in last_reply.lower()
        for phrase in ("how's your day", "how are you", "how's it going")
    )
    replies = {
        "hi": f"Hey{address}! How's your day going?",
        "hello": f"Hey{address}! How's your day going?",
        "hey": f"Hey{address}! How's your day going?",
        "good morning": "Good morning! Hope your day starts nicely. Got anything planned?",
        "good afternoon": "Good afternoon! How's your day going so far?",
        "good evening": "Good evening! How has your day been?",
        "how are you": "I'm doing well and ready to think. How are you doing?",
        "thanks": "You're welcome! Happy to help.",
        "thank you": "You're welcome! Happy to help.",
        "im bored": "Want a comparison, a math puzzle, a fun fact, or a coding idea?",
        "i am bored": "Want a comparison, a math puzzle, a fun fact, or a coding idea?",
        "tell me a joke": "Why did the computer get cold? It left its Windows open.",
        "joke": "Why did the computer get cold? It left its Windows open.",
        "fun fact": "Fun fact: a group of flamingos is called a flamboyance.",
    }
    if text in replies:
        return replies[text]
    if asked_how_you_are and text in {"solid", "chill", "alright", "ok", "okay", "meh"}:
        return "Gotcha! What do you want to explore today?"
    return None


def is_greeting_in_file(word, nouns):
    definition = nouns.get(word, "").lower()
    return any(clue in definition for clue in GREETING_CLUES)


def simplify_definition(definition):
    short = re.sub(r"\([^)]*\)", "", definition)
    short = short.split(";")[0].split(":")[0]
    short = re.sub(r"\s+", " ", short).strip(" ,.")
    return f"In simple words, it is {short[0].lower() + short[1:]}." if short else definition


def solve_math(text):
    expr = text.lower()
    expr = re.sub(r"\bwhat is\b|\bcalculate\b|\bsolve\b|\?", "", expr)
    expr = re.sub(r"\bplus\b", "+", expr)
    expr = re.sub(r"\bminus\b", "-", expr)
    expr = re.sub(r"\btimes\b|\bmultiplied by\b", "*", expr)
    expr = re.sub(r"\bdivided by\b", "/", expr)
    expr = re.sub(r"\bto the power of\b", "**", expr)
    expr = expr.strip().replace("^", "**")
    if not expr or not re.search(r"[\d]|\bpi\b|\be\b", expr):
        return None
    if not re.fullmatch(r"[a-z0-9\s+*/().,%-]+", expr):
        return None

    def eval_node(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in SAFE_MATH_CONSTS:
                return SAFE_MATH_CONSTS[node.id]
            raise ValueError("Unknown name")
        if isinstance(node, ast.BinOp) and type(node.op) in MATH_OPS:
            left = eval_node(node.left)
            right = eval_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large")
            return MATH_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in MATH_OPS:
            return MATH_OPS[type(node.op)](eval_node(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in SAFE_MATH_FUNCS:
                raise ValueError("Unsafe function")
            args = [eval_node(arg) for arg in node.args]
            return SAFE_MATH_FUNCS[node.func.id](*args)
        raise ValueError("Unsupported expression")

    try:
        result = eval_node(ast.parse(expr, mode="eval").body)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return result
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, ArithmeticError):
        return None


def convert_units(text):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*([a-zA-Z]+)\s+(?:to|in|into)\s+([a-zA-Z]+)", text.lower())
    if not m:
        return None
    amount = float(m.group(1))
    src, dst = m.group(2), m.group(3)
    if src in {"c", "celsius"} and dst in {"f", "fahrenheit"}:
        return f"{amount:g} °C is {round(amount * 9 / 5 + 32, 2):g} °F."
    if src in {"f", "fahrenheit"} and dst in {"c", "celsius"}:
        return f"{amount:g} °F is {round((amount - 32) * 5 / 9, 2):g} °C."
    if src in UNIT_FACTORS and dst in UNIT_FACTORS:
        kind_s, factor_s = UNIT_FACTORS[src]
        kind_d, factor_d = UNIT_FACTORS[dst]
        if kind_s == kind_d:
            result = amount * factor_s / factor_d
            return f"{amount:g} {src} is {round(result, 4):g} {dst}."
    return None


def main():
    nouns = load_pairs(NOUN_FILE)
    everyday = load_pairs(EVERYDAY_FILE)
    coding = load_pairs(CODING_FILE)
    for k, v in SMART_BUILTINS.items():
        if k not in coding:
            coding[k] = v
            save_pair(CODING_FILE, k, v)

    memory = load_memory()
    graph = MiniKnowledgeGraph()
    brain = BM25Brain({**coding, **everyday}, ratings=memory["ratings"], graph=graph)
    all_noun_words = list(nouns.keys())
    last_topic = None
    last_raw_def = None
    last_related = []

    print(
        f"Pip v8 is ready! Indexed {len(brain.entries)} Q&A entries + {len(nouns)} nouns.\n"
        "Try: 'compare compiler and interpreter', 'sqrt(144) + pi', 'memory', or 'quit'.\n"
    )

    while True:
        previous = memory.get("previous", "")
        prompt = f"Ask me anything! (Enter repeats '{previous}'): " if previous else "Ask me anything! I do not search on the internet, so if you ask me something HARD i might not know, If i don't, you can teach me! Everything i know is stored in my code and some text files. If you ask me 'Who made you' It will show that you did. you did not. the person who made me was to lazy to fiz that bug. "
        try:
            raw = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            pip_say("Bye!", memory)
            break

        if not raw:
            if previous:
                raw = previous
            else:
                continue
        if raw.lower() in {"quit", "exit", "bye"}:
            pip_say("Bye!", memory)
            break

        infer_message_style(memory, raw)
        small_talk = small_talk_response(raw, memory, LAST_REPLY)
        if small_talk:
            memory["previous"] = raw
            save_memory(memory)
            pip_say(small_talk, memory)
            continue

        cleaned = clean_text(raw)
        remembered, confirmation = handle_memory_command(memory, raw)
        if remembered:
            pip_say(confirmation, memory)
            memory["previous"] = raw
            save_memory(memory)
            continue

        if re.search(
            r"\b(last|la+t)\s+(thing|message|line)\s+you\s+said\b|\bwhat did you (?:just )?say\b|\brepeat that\b",
            cleaned,
        ):
            if LAST_REPLY:
                pip_say(f'I said: "{LAST_REPLY}"', memory, remember_reply=False)
            else:
                pip_say("I haven't said anything yet!", memory, remember_reply=False)
            memory["previous"] = raw
            save_memory(memory)
            continue

        resolved_raw = resolve_pronouns(raw, last_topic)
        words = cleaned.split()

        if cleaned in AGREE_PHRASES or cleaned in PRAISE_PHRASES:
            if last_topic:
                memory["ratings"][last_topic] = memory["ratings"].get(last_topic, 0) + 1
                save_memory(memory)
                pip_say(f"Noted — boosting my confidence on '{last_topic}'!", memory)
            else:
                pip_say("Thanks! What should we tackle next?", memory)
            continue

        if cleaned in DISAGREE_PHRASES:
            if last_topic:
                memory["ratings"][last_topic] = memory["ratings"].get(last_topic, 0) - 1
                save_memory(memory)
                fix = input("Pip: My bad! What is the right answer so I can learn it? ").strip()
                if fix:
                    save_pair(EVERYDAY_FILE, last_topic, fix)
                    brain.add(last_topic, fix)
                    pip_say(f"Updated '{last_topic}' in everyday_clean.txt!", memory)
            else:
                pip_say("I don't have a recent answer to correct yet.", memory)
            continue

        if cleaned in FOLLOWUP_PHRASES:
            if last_raw_def:
                pip_say(f"Full note for {last_topic}: {last_raw_def}", memory)
            elif last_related:
                pip_say("Related topics in my files: " + ", ".join(last_related), memory)
            else:
                pip_say("Ask me about a topic first, then say 'tell me more'!", memory)
            continue

        comparison = try_compare(resolved_raw, brain)
        if comparison:
            pip_say(comparison, memory)
            last_topic = cleaned
            continue

        graph_answer = graph.answer_yes_no(resolved_raw)
        if graph_answer:
            pip_say(graph_answer, memory)
            last_topic = cleaned
            continue

        converted = convert_units(resolved_raw)
        if converted:
            pip_say(converted, memory)
            last_topic = cleaned
            last_raw_def = None
            last_related = []
            continue

        math_result = solve_math(resolved_raw)
        if math_result is not None:
            pip_say(f"The answer is {math_result}.", memory)
            last_topic = resolved_raw
            last_raw_def = None
            last_related = []
            continue

        if words and any(is_greeting_in_file(w, nouns) for w in words):
            pip_say("Hi! I am Pip v8, running BM25 search and fact-chaining locally.", memory)
            if all(is_greeting_in_file(w, nouns) for w in words):
                continue

        key, answer, was_typo, related = brain.search(cleaned)
        if answer is not None:
            if was_typo:
                pip_say(f"I think you meant '{key}'.", memory)
            pip_say(answer, memory)
            if related:
                pip_say("Related topics: " + ", ".join(related), memory)
            last_topic = key
            last_raw_def = None
            last_related = related
            continue

        topic_words = [w for w in words if w not in STOP_WORDS and not is_greeting_in_file(w, nouns)]
        matched_any = False
        for w in topic_words:
            match = w
            if match not in nouns and len(w) >= 5:
                close = difflib.get_close_matches(w, all_noun_words, n=1, cutoff=0.82)
                if close:
                    match = close[0]
                    pip_say(f"I think you meant '{match}'.", memory)
            if match in nouns:
                pip_say(f"{match}: {simplify_definition(nouns[match])}", memory)
                last_topic = match
                last_raw_def = nouns[match]
                last_related = []
                matched_any = True

        if not matched_any:
            teach = input("Pip: I don't know that yet. Teach me (or press Enter to skip): ").strip()
            if teach:
                bucket = input("Save to [c]oding or [e]veryday? ").strip().lower()
                target = CODING_FILE if bucket == "c" else EVERYDAY_FILE
                save_pair(target, cleaned, teach)
                brain.add(cleaned, teach)
                last_topic = cleaned
                last_raw_def = teach
                last_related = []
                pip_say(f"Learned and indexed in {target.name}!", memory)

        memory["previous"] = raw
        save_memory(memory)


# Add at the bottom of pip_engine.py (replacing def main() and if __name__ == "__main__":)
class PipSession:
    def __init__(self):
        self.nouns = load_pairs(NOUN_FILE)
        self.everyday = load_pairs(EVERYDAY_FILE)
        self.coding = load_pairs(CODING_FILE)
        for k, v in SMART_BUILTINS.items():
            if k not in self.coding:
                self.coding[k] = v
                save_pair(CODING_FILE, k, v)
        self.memory = load_memory()
        self.graph = MiniKnowledgeGraph()
        self.brain = BM25Brain(
            {**self.coding, **self.everyday},
            ratings=self.memory["ratings"],
            graph=self.graph,
        )
        self.all_noun_words = list(self.nouns.keys())
        self.last_topic = None
        self.last_raw_def = None
        self.last_related = []
        self.pending = None  # "fix" or "teach_answer" or ("teach_bucket", cleaned, answer)

    def _say(self, text, out, remember_reply=True):
        global LAST_REPLY
        if text.startswith("Pip: "):
            text = text[5:]
        final = personalize_response(text, self.memory)
        if remember_reply:
            LAST_REPLY = final
        out.append(final)

    def reply(self, raw):
        raw = raw.strip()
        out = []
        if not raw:
            prev = self.memory.get("previous", "")
            if not prev:
                return ["Ask me anything!"]
            raw = prev

        # Handle multi-step prompts that used input() in the terminal
        if self.pending == "fix":
            self.pending = None
            if self.last_topic:
                save_pair(EVERYDAY_FILE, self.last_topic, raw)
                self.brain.add(self.last_topic, raw)
                self._say(f"Updated '{self.last_topic}' in everyday_clean.txt!", out)
            return out

        if isinstance(self.pending, tuple) and self.pending[0] == "teach_answer":
            _, cleaned_q = self.pending
            self.pending = ("teach_bucket", cleaned_q, raw)
            return ["Save to [c]oding or [e]veryday?"]

        if isinstance(self.pending, tuple) and self.pending[0] == "teach_bucket":
            _, cleaned_q, teach = self.pending
            self.pending = None
            target = CODING_FILE if raw.lower().startswith("c") else EVERYDAY_FILE
            save_pair(target, cleaned_q, teach)
            self.brain.add(cleaned_q, teach)
            self.last_topic = cleaned_q
            self.last_raw_def = teach
            self.last_related = []
            self._say(f"Learned and indexed in {target.name}!", out)
            return out

        infer_message_style(self.memory, raw)
        small_talk = small_talk_response(raw, self.memory, LAST_REPLY)
        if small_talk:
            self.memory["previous"] = raw
            save_memory(self.memory)
            self._say(small_talk, out)
            return out

        cleaned = clean_text(raw)
        remembered, confirmation = handle_memory_command(self.memory, raw)
        if remembered:
            self._say(confirmation, out)
            self.memory["previous"] = raw
            save_memory(self.memory)
            return out

        if re.search(
            r"\b(last|la+t)\s+(thing|message|line)\s+you\s+said\b|\bwhat did you (?:just )?say\b|\brepeat that\b",
            cleaned,
        ):
            msg = f'I said: "{LAST_REPLY}"' if LAST_REPLY else "I haven't said anything yet!"
            self._say(msg, out, remember_reply=False)
            self.memory["previous"] = raw
            save_memory(self.memory)
            return out

        resolved_raw = resolve_pronouns(raw, self.last_topic)
        words = cleaned.split()

        if cleaned in AGREE_PHRASES or cleaned in PRAISE_PHRASES:
            if self.last_topic:
                self.memory["ratings"][self.last_topic] = self.memory["ratings"].get(self.last_topic, 0) + 1
                save_memory(self.memory)
                self._say(f"Noted — boosting my confidence on '{self.last_topic}'!", out)
            else:
                self._say("Thanks! What should we tackle next?", out)
            return out

        if cleaned in DISAGREE_PHRASES:
            if self.last_topic:
                self.memory["ratings"][self.last_topic] = self.memory["ratings"].get(self.last_topic, 0) - 1
                save_memory(self.memory)
                self.pending = "fix"
                out.append("My bad! What is the right answer so I can learn it?")
            else:
                self._say("I don't have a recent answer to correct yet.", out)
            return out

        if cleaned in FOLLOWUP_PHRASES:
            if self.last_raw_def:
                self._say(f"Full note for {self.last_topic}: {self.last_raw_def}", out)
            elif self.last_related:
                self._say("Related topics in my files: " + ", ".join(self.last_related), out)
            else:
                self._say("Ask me about a topic first, then say 'tell me more'!", out)
            return out

        comparison = try_compare(resolved_raw, self.brain)
        if comparison:
            self._say(comparison, out)
            self.last_topic = cleaned
            return out

        graph_answer = self.graph.answer_yes_no(resolved_raw)
        if graph_answer:
            self._say(graph_answer, out)
            self.last_topic = cleaned
            return out

        converted = convert_units(resolved_raw)
        if converted:
            self._say(converted, out)
            self.last_topic, self.last_raw_def, self.last_related = cleaned, None, []
            return out

        math_result = solve_math(resolved_raw)
        if math_result is not None:
            self._say(f"The answer is {math_result}.", out)
            self.last_topic, self.last_raw_def, self.last_related = resolved_raw, None, []
            return out

        if words and any(is_greeting_in_file(w, self.nouns) for w in words):
            self._say("Hi! I am Pip v8, running BM25 search and fact-chaining locally.", out)
            if all(is_greeting_in_file(w, self.nouns) for w in words):
                return out

        key, answer, was_typo, related = self.brain.search(cleaned)
        if answer is not None:
            if was_typo:
                self._say(f"I think you meant '{key}'.", out)
            self._say(answer, out)
            if related:
                self._say("Related topics: " + ", ".join(related), out)
            self.last_topic, self.last_raw_def, self.last_related = key, None, related
            return out

        topic_words = [w for w in words if w not in STOP_WORDS and not is_greeting_in_file(w, self.nouns)]
        matched_any = False
        for w in topic_words:
            match = w
            if match not in self.nouns and len(w) >= 5:
                close = difflib.get_close_matches(w, self.all_noun_words, n=1, cutoff=0.82)
                if close:
                    match = close[0]
                    self._say(f"I think you meant '{match}'.", out)
            if match in self.nouns:
                self._say(f"{match}: {simplify_definition(self.nouns[match])}", out)
                self.last_topic = match
                self.last_raw_def = self.nouns[match]
                self.last_related = []
                matched_any = True

        if not matched_any:
            self.pending = ("teach_answer", cleaned)
            out.append("I don't know that yet. Type the answer to teach me!")

        self.memory["previous"] = raw
        save_memory(self.memory)
        return out

