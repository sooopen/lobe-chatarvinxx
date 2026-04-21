import urllib.request
import re
import subprocess

def is_native_spelling(word):
    # 'q', 'w', 'x' are foreign. Note: fully assimilated words often use ks instead of x (e.g. boksz), but some like kódex keep x. We exclude 'x'.
    if re.search(r'[qwx]', word):
        return False
    # Non-digraph 'y'
    if re.search(r'(?<![glnt])y', word):
        return False
    # Foreign vowel clusters
    if re.search(r'(ieu|eau|ou)', word):
        return False

    known_foreign = {
        'after', 'aerob', 'clown', 'queer', 'spray', 'happy', 'funky', 'doyen', 'henry',
        'file', 'team', 'rock', 'show'
    }
    # Notice we removed 'email' from the foreign list. The user said: "vagy az email, amit használunk az írott nelvben", meaning we should keep it.
    if word in known_foreign:
        return False

    return True

def is_archaic_or_dialect(word):
    archaic_blacklist = {
        'abbiz', 'ebiz', 'aggik', 'aggul', 'csuda', 'immár', 'kelme', 'monda',
        'onnét', 'innét', 'emígy', 'imígy', 'amúgy', 'lator', 'türbe', 'rótta',
        'szítt', 'lévén', 'vevé', 'tevé', 'vivé', 'hivé', 'vevék', 'tevék', 'vivék',
        'hivék', 'valék', 'valál', 'valók', 'imhol', 'amhol', 'itten', 'ottan',
        'emitt', 'amott', 'bizon', 'bizam', 'nini', 'atyám', 'anyám', 'fiam',
        'fiad', 'leány', 'atyus', 'anyus', 'avítt', 'csízi', 'dalia', 'delej',
        'dézsm', 'ebad', 'ebat', 'elez', 'engem', 'téged', 'őtet', 'mink', 'tite',
        'őköt', 'őtök', 'övéi', 'övéit', 'övék', 'övéké', 'imitt', 'idább', 'odább',
        'olybá', 'orvul', 'vajha', 'tyűha', 'tészi', 'vészi', 'viszi', 'bárha'
    }

    if word in archaic_blacklist:
        return True
    if re.search(r'biz$', word): return True
    if re.search(r'nnét$', word): return True
    if re.search(r'mígy$', word) and word != 'amígy': return True
    return False

def generate():
    url = "https://raw.githubusercontent.com/LibreOffice/dictionaries/master/hu_HU/hu_HU.dic"
    print("Downloading dictionary...")
    response = urllib.request.urlopen(url)
    data = response.read().decode('utf-8')
    lines = data.splitlines()

    valid_chars = set("abcdefghijklmnopqrstuvwxyzáéíóöőúüű")
    candidates = set()

    print("Parsing dictionary...")
    for line in lines[1:]:
        word_part = line.split('/')[0].strip()
        word_part = word_part.split('\t')[0].strip()

        if len(word_part) == 5:
            if all(c in valid_chars for c in word_part):
                if is_native_spelling(word_part) and not is_archaic_or_dialect(word_part):
                    candidates.add(word_part)

    print("Filtering inflected forms using hunspell...")
    input_data = '\n'.join(candidates)
    res = subprocess.run(['hunspell', '-m', '-d', 'hu_HU'], input=input_data.encode('utf-8'), capture_output=True)
    output = res.stdout.decode('utf-8').splitlines()

    words = set()
    for line in output:
        if not line.strip(): continue
        parts = line.split(maxsplit=1)
        if len(parts) == 2:
            word = parts[0]
            morph = parts[1]

            # Find the root of the word
            root = word
            for tag in morph.split():
                if tag.startswith('st:'):
                    root = tag[3:]
                    break

            # If the root is the same as the word, it's a lemma (base form)
            if root == word:
                words.add(word)

    words = sorted(list(words))
    print(f"Found {len(words)} modern uninflected base words of 5 characters.")

    with open('magyar_5_betus_szavak.txt', 'w', encoding='utf-8') as f:
        for w in words:
            f.write(w + '\n')
    print("File saved to magyar_5_betus_szavak.txt")

if __name__ == "__main__":
    generate()
