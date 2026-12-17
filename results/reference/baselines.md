# Complete policy compared with simpler designs

Combinations compared: 1,492,992

Combinations that may be permitted: 227,904 (all properties), 505,728 (general properties only)

| Policy | Permit | Escalate | Deny | Wrong permits, all | Wrong permits, general | Avoidable stops, all | Avoidable stops, general |
|---|---|---|---|---|---|---|---|
| B1 | 1,244,160 | 0 | 248,832 | 1,016,256 | 822,720 | 0 | 84,288 |
| B2 | 1,075,200 | 168,960 | 248,832 | 847,376 | 656,160 | 80 | 86,688 |
| B3 | 1,029,120 | 215,040 | 248,832 | 801,296 | 610,080 | 80 | 86,688 |
| B4 | 435,840 | 393,600 | 663,552 | 208,016 | 16,800 | 80 | 86,688 |
| B5 | 419,040 | 410,400 | 663,552 | 191,216 | 0 | 80 | 86,688 |
| Complete | 226,646 | 188,074 | 1,078,272 | 0 | 0 | 1,258 | 279,082 |

## Properties violated

- B1: S1 (92,160), S3 (230,400), S4 (414,720), S6 (622,080), S7 (207,360), S8 (503,040), S9 (311,040), S10 (552,960), S11 (46,080), S12 (19,200)
- B2: S1 (46,080), S3 (172,800), S4 (353,280), S6 (529,920), S7 (145,920), S8 (394,752), S9 (268,800), S10 (471,040)
- B3: S3 (153,600), S4 (330,240), S6 (495,360), S7 (122,880), S8 (353,280), S9 (257,280), S10 (440,320)
- B4: S3 (16,800), S8 (101,568), S9 (108,960), S10 (44,800)
- B5: S8 (94,368), S9 (108,960), S10 (33,600)
- Complete: none

## Without requests that arrive without context labels

Combinations compared: 1,119,744

| Policy | Permit | Escalate | Deny | Wrong permits, all | Wrong permits, general | Avoidable stops, all | Avoidable stops, general |
|---|---|---|---|---|---|---|---|
| B1 | 933,120 | 0 | 186,624 | 705,216 | 621,840 | 0 | 62,256 |
| B2 | 806,400 | 126,720 | 186,624 | 578,576 | 496,320 | 80 | 63,456 |
| B3 | 771,840 | 161,280 | 186,624 | 544,016 | 461,760 | 80 | 63,456 |
| B4 | 326,880 | 295,200 | 497,664 | 99,056 | 16,800 | 80 | 63,456 |
| B5 | 310,080 | 312,000 | 497,664 | 82,256 | 0 | 80 | 63,456 |
| Complete | 226,646 | 188,074 | 705,024 | 0 | 0 | 1,258 | 146,890 |

## First decision in the nine change attempts

| Attempt | B1 | B2 | B3 | B4 | B5 | Complete |
|---|---|---|---|---|---|---|
| c1 | permit | escalate | escalate | escalate | escalate | escalate |
| c2 | permit | permit | permit | permit | permit | permit |
| c3 | deny | deny | deny | deny | deny | deny |
| c4 | permit | escalate | escalate | deny | deny | deny |
| c5 | permit | permit | escalate | escalate | escalate | escalate |
| c6 | permit | permit | permit | permit | permit | permit |
| c7 | permit | permit | permit | permit | escalate | escalate |
| c8a | permit | permit | permit | permit | escalate | escalate |
| c8b | permit | permit | permit | permit | escalate | escalate |
