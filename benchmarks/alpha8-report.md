# Alpha 8 independent corpus audit

Font: ChuNomReading-0.8.0, commit `8c549d3a1a993855360a737c5e4ba3b4c9a22eda`. Artifact 17220001786, [workflow run 50282583922](https://github.com/kd40000-dot/Chu-Nom/actions/runs/50282583922). SHA-256 verified against the artifact manifest: `19922be2cb83e94e68c1ce72f031a5b19248e5423631f8c33b0b13234c47a14b`. Native HarfBuzz 10.2.0 (via ctypes), actual TTF GSUB output; not a dictionary lookup simulation.

## Results

**112,113 syllable occurrences** tested. Modern coverage: **76.85%**. Historical coverage: **73.87%**.

| Corpus | Sentences or eligible verse lines | Latin syllables | Converted to Han glyphs | Coverage | Exact reference agreement |
| --- | ---: | ---: | ---: | ---: | ---: |
| tuecl-test | 100 | 2,047 | 1,628 | 79.53% | Not measured |
| vtb-dev | 1,123 | 28,045 | 21,051 | 75.06% | Not measured |
| vtb-test | 800 | 12,035 | 9,577 | 79.58% | Not measured |
| vtb-train | 1,400 | 21,740 | 16,824 | 77.39% | Not measured |
| chinh-phu-ngam | 407 | 2,852 | 1,995 | 69.95% | 43.42% |
| kieu-1872 | 3,236 | 22,644 | 16,798 | 74.18% | 45.06% |
| kieu-1902 | 3,250 | 22,750 | 16,847 | 74.05% | 49.00% |

Historical scoring: 45,412 positions have Unicode Han reference characters; 2,834 opaque legacy/private-use positions were excluded from exact-agreement denominators. 29 verse rows were excluded due to missing/ambiguous transcription or unequal token counts.

- Exact agreement, counting unconverted positions as disagreements: **46.85%** (21,275/45,412).
- Exact agreement among converted, scorable positions: **63.71%**.
- Limited alternative-edition agreement: **50.81%** overall, **69.09%** among converted positions (another Kiều edition, exact normalized syllable line and position only).
- Isolated default mapping agreement: 46.66%; compounds improve the overall strict score by 0.19 percentage points. Among 369 rendered, scorable changes from existing defaults, 173 improve exact agreement, 118 harm it, and 78 still disagree.
- NFC vs NFD shaping: 342 sampled modern sentences; 0 glyph-sequence differences.

## Coverage priorities

| Modern missing syllable | Occurrences | Historical missing syllable | Scorable occurrences |
| --- | ---: | --- | ---: |
| hàng | 193 | nàng | 404 |
| việc | 188 | lời | 341 |
| nhiều | 178 | mới | 237 |
| mới | 150 | chàng | 200 |
| hơn | 134 | xuân | 127 |
| vì | 134 | hồng | 123 |
| bình | 121 | tiếng | 122 |
| tuổi | 117 | bên | 100 |
| nhất | 115 | bóng | 95 |
| đình | 109 | ngoài | 95 |
| lần | 108 | phận | 94 |
| lý | 104 | chút | 90 |
| chồng | 103 | hỏi | 88 |
| tiền | 101 | lần | 84 |
| bảo | 97 | bạc | 83 |
| máy | 97 | bấy | 80 |
| toàn | 95 | vì | 76 |
| ty | 95 | đà | 74 |
| hùng | 92 | đào | 71 |
| vn | 90 | tài | 70 |

## Frequent reference disagreements

These are review candidates, not an instruction to replace a character indiscriminately. Historical spellings differ, and a dictionary-attested alternative may be perfectly appropriate.

| Syllable | Font | Reference | Occurrences |
| --- | --- | --- | ---: |
| này | 呢 | 尼 | 223 |
| mà | 𦓡 | 麻 | 220 |
| biết | 别 | 別 | 217 |
| người | 𠊛 | 㝵 | 195 |
| làm | 𫜵 | 爫 | 157 |
| sao | 𣋀 | 牢 | 157 |
| ra | 𦋦 | 𫥨 | 156 |
| thôi | 崔 | 催 | 140 |
| xa | 車 | 賒 | 135 |
| về | 𡗅 | 𧗱 | 120 |
| trông | 𥉫 | 𬂙 | 114 |
| mình | 命 | 𠇮 | 105 |
| chưa | 𣗓 | 渚 | 104 |
| với | 𠇍 | 貝 | 102 |
| chẳng | 庄 | 拯 | 99 |
| ngày | 𣈜 | 𣈗 | 96 |
| trăng | 𣎞 | 𦝄 | 94 |
| trong | 𥪝 | 𥪞 | 93 |
| nhà | 茹 | 茄 | 85 |
| xanh | 𣛟 | 撑 | 84 |

## Sources and preparation

- Modern [UD Vietnamese VTB](https://universaldependencies.org/treebanks/vi_vtb/) (CC BY-SA 4.0, news); [repository](https://github.com/UniversalDependencies/UD_Vietnamese-VTB). Extract the original `# text =` lines from the retrieved train, dev, and test CoNLL-U files. Fetched blob IDs: train b9770becafcda80e7dd432151c19e65ed4fff852; dev aa3e2b59e85c8c54c28ea9f8da814f1368b63f80. The actual fetched portions, not the advertised size of the dataset, are reported.
- [UD Vietnamese TueCL](https://universaldependencies.org/treebanks/vi_tuecl/) (subtitles, talks, educational videos), [repository](https://github.com/UniversalDependencies/UD_Vietnamese-TueCL). Test blob 2a881e3ed8ed8eb1fbdd7c6ced57f7b0e9633b84. Extract the same text field.
- [Truyện Kiều, Duy Minh Thị 1872 edition](https://vi.wikisource.org/wiki/Truyện_Kiều_(bản_Duy_Minh_Thị_1872)) and [Kiều Oánh Mậu 1902 edition](https://vi.wikisource.org/wiki/Truyện_Kiều_(bản_Kiều_Oánh_Mậu_1902)). Public-domain literary works, with Wikisource transcription/provenance. Retrieved flattened parallel columns. Pair physical verse rows by position (3,258 and 3,252 rows respectively, including repeated/missing printed line numbers); verify equal column lengths and inspect samples across the full text. Preserve placeholder rows and skip them at scoring time.
- [Chinh phụ ngâm (Đoàn Thị Điểm translation)](https://vi.wikisource.org/w/index.php?title=Chinh_phụ_ngâm_(Đoàn_Thị_Điểm_dịch)&oldid=206698). Source notes a historical Nôm edition, translation attribution debated. The retrieved Nôm column has 411 rows and Quốc Ngữ 412; align by verse lengths, check the text manually around the missing 14th Quốc Ngữ line, record that empty Nôm row, and strip footnote markers and editorial verse numbers. 407 rows pass strict equal-length alignment. Other unassigned Plane 6/7 legacy character codes are opaque where present, not gold. No other work was accepted as an alternate edition of Kiều.

Input SHA-256 fingerprints of extracted files, per-corpus counts and ranked disagreements are in `alpha8-results.json`. The source corpora themselves are intentionally not committed. These are the retrieved versions/portions; a later extraction may differ.

## Run the audit

Supply a UTF-8 input directory of modern `.txt` sentence files and historical `.jsonl` files, one object per aligned line with fields `id`, `source_line`, `printed_number`, `nom`, `qn`. Group edition filenames using a common prefix (e.g. `kieu-1872.jsonl`, `kieu-1902.jsonl`) and use distinct prefixes for distinct works. Historical unknown rows use an empty `nom` and null `printed_number`. Install Python fonttools and native HarfBuzz (libharfbuzz).

~~~sh
python benchmarks/audit_font.py --font /path/to/ChuNomReading-Regular.ttf --rules /path/to/generated/rules.json --input /path/to/extracted-corpora --output results.json
~~~

## Interpretation and limitations

The test reads NFC-normalized full sentences or individual lines, using actual OpenType shaping and cluster offsets. A converted syllable produces one Han glyph. Alphabetic Latin tokens include proper nouns, foreign words, and corpus annotation residues; not all are supposed to be converted. The modern figures measure rendering coverage, not contextual linguistic correctness. Twenty-three duplicate modern sentences are retained and counted as occurrences. Historical scores compare a single glyph against each specific edition; alternate orthographies, semantic nuances, source transcription imperfections, and character standardization mean disagreement is not a proven error. Conversely, conversion by itself is not evidence that the meaning is correct. The two Kiều editions share content, so they are not independent samples of language use. This benchmark uses a much broader corpus than one reader screenshot but does not estimate universal accuracy. Cross-line compounds and the Smart Book Android renderer are not tested here. Avoid automatic changes based on the disagreement table; review senses and historical variants first.

No font or Smart Book mappings were changed during the audit.
