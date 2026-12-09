# A3 detection beyond P + A2: first pass, one reason per group (post hoc, decisions 10.11)

AI first pass (2026-12-09), to be checked and adopted or changed by the student, as for the other A3
reviews. Judged against the skeleton only. Rule: *documented* if at least one detecting A3 test fails
because the fault breaks a property the skeleton states; *undocumented* if every detecting test fails
only on a detail the skeleton leaves open; *unclear* if the skeleton is genuinely open on the point.
A faulty version keeps the reference's return shape and key names, so a test that pins the shape can
still fail on the faulty version for a documented reason (a wrong value inside that shape).

| id | group | fault | verdict | reason |
|---|---|---|---|---|
| D-1 | csn_125/6b32 | `prefixMin` loop starts at `a` instead of `a + 1` | documented | after `update(0, 10)` it returns inf; "sets t[a] to the minimum of t[a] and val" bounds t[0] by 10 whatever the start value |
| D-2 | csn_142/4462 | common data template replaced by the tool-specific one | documented | `sources` (and the other common keys) missing; the class docstring lists `'sources': []` as available project data |
| D-3 | csn_142/553d | tool-specific template replaced by the common one | documented | `template` key missing; listed as `'template' : []` |
| D-4 | csn_142/ba57 | tool-specific template merged the wrong way round | documented | `template` key missing, as D-3 |
| D-5 | csn_162/08a1 | multi-line comment returned as one element | documented | `['NOTE first\nsecond']` is not a "list of lines" (the T1-49 property, kept valid) |
| D-6 | csn_162/243c | first comment line dropped | documented (borderline) | `"a\nb"` gives `['NOTE', 'b']`: part of the comment is lost; the detecting test's form ("a" as its own element) is stricter than the docstring, but it fails because "a" is missing entirely |
| D-7 | csn_162/9a7a | one-line comment given in the two-line form | undocumented | `['NOTE', 'text']` instead of `['NOTE text']`; the docstring fixes no format |
| D-8 | csn_162/f3e0 | multi-line comment returned as one element | documented | as D-5 |
| D-9 | csn_53/16b9 | bit range `1..n` instead of `0..n-1` | documented | `Bits(2)(1)` gives `[False, False]`: matches neither bit order, the integer is lost |
| D-10 | csn_53/5138 | `val >> i == 1` instead of `& 1` | documented | `Bits(4)(5)` gives `[F, F, T, F]`: matches neither order |
| D-11 | csn_53/8ec2 | `& 2` instead of `& 1` | documented | `Bits(2)(1)` gives `[False, False]` |
| D-12 | csn_53/d41e | `n - 1` bits | documented | "a specified number of True/False bits" |
| D-13 | csn_82/09d8 | end of string never handled | documented | `relevant_part("word", 1)` subword `"wor"` |
| D-14 | csn_82/1c9a | end always set to the string end | documented | subword `"foo bar"` instead of `"foo"` |
| D-15 | csn_82/1e9f | start without `+ 1` | documented | subword includes the space or wraps to the last character |
| D-16 | csn_82/5ed2 | end one short | documented | subword `"wor"` |
| D-17 | csn_82/849a | end condition inverted | documented | subword runs to the end of the string |
| D-18 | csn_82/8c39 | fourth tuple element `pos - start - 1` | undocumented | the subword is unchanged; every detecting test asserts the undocumented fourth element |
| D-19 | csn_82/930c | `return` removed | documented | the method returns `None`, so no subword is calculated |
| D-20 | csn_82/aad8 | end condition `> -1` | documented | subword runs to the end of the string |
| D-21 | post_132/a27e | `horizontal_offset` exported as the vertical offset | documented (borderline) | the export ignores a documented parameter ("背景水平偏移"); rests on reading "生成子JSON数据" as the background's documented parameters |
| D-22 | post_165/3875 | `add_visited_urls` stores nothing | documented | "Add URLs to the set of visited URLs" / "Get list of all visited URLs" |
| D-23 | post_219/2be7 | no averages computed | documented | "with calculated averages"; two detecting tests check the averages without key names |
| D-24 | post_227/837b | truncation only at exactly `max_length` | documented (borderline) | a 100-character message comes back whole although `get_preview(max_length=50)`; rests on the signature's parameter, the docstring says only "preview" |
| D-25 | post_227/b008 | 49 instead of 50 characters kept | undocumented | how many characters a preview keeps, and the `'...'`, are not stated |
| D-26 | post_249/885c | `to_dict` key `contents` instead of `content` | documented (borderline) | breaks the round trip `from_dict(m.to_dict())` (v2 test_h_11 builds its dict from `to_dict` itself); same round-trip reading as post_64 in the pre-check (10.4) |
| D-27 | post_41/aad2 | separator 59 instead of 60 characters | undocumented | separator length not stated |
| D-28 | post_42/3f9d | blank line before the first section instead of between sections | unclear | with `top=0` the layout starts with a blank line, which looks like a top margin of 1; but how sections are separated is not stated |
| D-29 | post_42/aedf | blank line before every section | unclear | as D-28 |

First pass: 23 documented (4 of them borderline), 4 undocumented, 2 unclear.
Per version: v1 22 documented / 3 undocumented / 2 unclear of 27; v2 20 / 4 / 2 of 26.

The earlier caveat (10.11) expected many undocumented detections on csn_53, csn_82 and csn_162. It does
not hold: on csn_53 all four faults change the bits so that they match neither order, and on csn_82
seven of eight change the subword itself. Only D-7 and D-18 on those tasks are undocumented.
