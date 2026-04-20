import urllib.request

def generate():
    url = "https://raw.githubusercontent.com/LibreOffice/dictionaries/master/hu_HU/hu_HU.dic"
    print("Downloading dictionary...")
    response = urllib.request.urlopen(url)
    data = response.read().decode('utf-8')
    lines = data.splitlines()

    valid_chars = set("abcdefghijklmnopqrstuvwxyzáéíóöőúüű")
    words = set()

    print("Parsing dictionary...")
    # Skip the first line as it's the word count
    for line in lines[1:]:
        # Get the base word
        # In Hunspell, base word is before '/' and/or tab
        word_part = line.split('/')[0].strip()
        word_part = word_part.split('\t')[0].strip()

        # Check if the word is exactly 5 characters
        if len(word_part) == 5:
            # Check if all characters are valid lowercase Hungarian letters
            # This automatically excludes capitalized words (names), abbreviations (all caps), hyphens, digits
            if all(c in valid_chars for c in word_part):
                words.add(word_part)

    words = sorted(list(words))
    print(f"Found {len(words)} base words of 5 characters.")

    with open('magyar_5_betus_szavak.txt', 'w', encoding='utf-8') as f:
        for w in words:
            f.write(w + '\n')
    print("File saved to magyar_5_betus_szavak.txt")

if __name__ == "__main__":
    generate()
