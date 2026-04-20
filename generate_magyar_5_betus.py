import urllib.request
import re

def is_native_spelling(word):
    """
    Checks if a word conforms to native Hungarian spelling rules,
    filtering out unassimilated foreign loanwords.
    """
    # Reject non-Hungarian letters: q, w, x
    if re.search(r'[qwx]', word):
        return False

    # Reject 'y' not preceded by g, l, n, or t (digraphs: gy, ly, ny, ty)
    if re.search(r'(?<![glnt])y', word):
        return False

    # Reject typical foreign vowel sequences
    if re.search(r'(ieu|eau|ou)', word):
        return False

    # Reject specific known unassimilated English/foreign loans that might otherwise pass
    known_foreign = {
        'after', 'aerob', 'clown', 'queer', 'spray', 'happy', 'funky', 'doyen', 'henry'
    }
    if word in known_foreign:
        return False

    return True

def generate():
    url = "https://raw.githubusercontent.com/LibreOffice/dictionaries/master/hu_HU/hu_HU.dic"
    print("Downloading dictionary...")
    response = urllib.request.urlopen(url)
    data = response.read().decode('utf-8')
    lines = data.splitlines()

    valid_chars = set("abcdefghijklmnopqrstuvwxyzáéíóöőúüű")
    words = set()

    print("Parsing dictionary...")
    for line in lines[1:]:
        word_part = line.split('/')[0].strip()
        word_part = word_part.split('\t')[0].strip()

        if len(word_part) == 5:
            # Check if all characters are valid lowercase Hungarian letters
            if all(c in valid_chars for c in word_part):
                # Apply foreign word filtering
                if is_native_spelling(word_part):
                    words.add(word_part)

    words = sorted(list(words))
    print(f"Found {len(words)} assimilated base words of 5 characters.")

    with open('magyar_5_betus_szavak.txt', 'w', encoding='utf-8') as f:
        for w in words:
            f.write(w + '\n')
    print("File saved to magyar_5_betus_szavak.txt")

if __name__ == "__main__":
    generate()
