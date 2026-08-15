/** Uzbek Cyrillic <-> Latin transliteration */

const CYR_TO_LAT: Record<string, string> = {
  А: "A", а: "a", Б: "B", б: "b", В: "V", в: "v",
  Г: "G", г: "g", Д: "D", д: "d", Е: "E", е: "e",
  Ё: "Yo", ё: "yo", Ж: "J", ж: "j", З: "Z", з: "z",
  И: "I", и: "i", Й: "Y", й: "y", К: "K", к: "k",
  Л: "L", л: "l", М: "M", м: "m", Н: "N", н: "n",
  О: "O", о: "o", П: "P", п: "p", Р: "R", р: "r",
  С: "S", с: "s", Т: "T", т: "t", У: "U", у: "u",
  Ф: "F", ф: "f", Х: "X", х: "x", Ц: "Ts", ц: "ts",
  Ч: "Ch", ч: "ch", Ш: "Sh", ш: "sh", Ъ: "'", ъ: "'",
  Ь: "", ь: "", Э: "E", э: "e", Ю: "Yu", ю: "yu",
  Я: "Ya", я: "ya", Ў: "O'", ў: "o'", Қ: "Q", қ: "q",
  Ғ: "G'", ғ: "g'", Ҳ: "H", ҳ: "h",
};

const LAT_TO_CYR: [string, string][] = [
  ["Yo", "Ё"], ["yo", "ё"], ["Yu", "Ю"], ["yu", "ю"],
  ["Ya", "Я"], ["ya", "я"], ["Sh", "Ш"], ["sh", "ш"],
  ["Ch", "Ч"], ["ch", "ч"], ["Ts", "Ц"], ["ts", "ц"],
  ["O'", "Ў"], ["o'", "ў"], ["G'", "Ғ"], ["g'", "ғ"],
  ["O`", "Ў"], ["o`", "ў"], ["G`", "Ғ"], ["g`", "ғ"],
  ["A", "А"], ["a", "а"], ["B", "Б"], ["b", "б"],
  ["D", "Д"], ["d", "д"], ["E", "Е"], ["e", "е"],
  ["F", "Ф"], ["f", "ф"], ["G", "Г"], ["g", "г"],
  ["H", "Ҳ"], ["h", "ҳ"], ["I", "И"], ["i", "и"],
  ["J", "Ж"], ["j", "ж"], ["K", "К"], ["k", "к"],
  ["L", "Л"], ["l", "л"], ["M", "М"], ["m", "м"],
  ["N", "Н"], ["n", "н"], ["O", "О"], ["o", "о"],
  ["P", "П"], ["p", "п"], ["Q", "Қ"], ["q", "қ"],
  ["R", "Р"], ["r", "р"], ["S", "С"], ["s", "с"],
  ["T", "Т"], ["t", "т"], ["U", "У"], ["u", "у"],
  ["V", "В"], ["v", "в"], ["X", "Х"], ["x", "х"],
  ["Y", "Й"], ["y", "й"], ["Z", "З"], ["z", "з"],
  ["'", "ъ"],
];

export function cyrillicToLatin(text: string): string {
  return [...text].map((ch) => CYR_TO_LAT[ch] ?? ch).join("");
}

export function latinToCyrillic(text: string): string {
  const result: string[] = [];
  let i = 0;
  while (i < text.length) {
    let matched = false;
    if (i + 1 < text.length) {
      const pair = text.slice(i, i + 2);
      for (const [lat, cyr] of LAT_TO_CYR) {
        if (lat.length === 2 && pair === lat) {
          result.push(cyr);
          i += 2;
          matched = true;
          break;
        }
      }
    }
    if (!matched) {
      const ch = text[i];
      for (const [lat, cyr] of LAT_TO_CYR) {
        if (lat.length === 1 && ch === lat) {
          result.push(cyr);
          matched = true;
          break;
        }
      }
      if (!matched) result.push(text[i]);
      i += 1;
    }
  }
  return result.join("");
}
