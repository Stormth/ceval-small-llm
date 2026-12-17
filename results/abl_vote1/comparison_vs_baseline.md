# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/abl_vote1`
- shared questions: 200
- fixed: 11
- broken: 16
- both wrong: 165

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:1 | accountant | C | None | C |
| accountant:val:29 | accountant | A | None | A |
| accountant:val:8 | accountant | B | None | B |
| art_studies:val:17 | art_studies | A | None | A |
| art_studies:val:28 | art_studies | A | None | A |
| art_studies:val:4 | art_studies | A | None | A |
| college_programming:val:21 | college_programming | D | None | D |
| electrical_engineer:val:33 | electrical_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:13 | environmental_impact_assessment_engineer | A | None | A |
| teacher_qualification:val:16 | teacher_qualification | A | None | A |
| teacher_qualification:val:42 | teacher_qualification | A | None | A |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| art_studies:val:10 | art_studies | C | C | None |
| art_studies:val:25 | art_studies | B | B | None |
| art_studies:val:6 | art_studies | A | A | C |
| civil_servant:val:14 | civil_servant | D | D | None |
| college_economics:val:20 | college_economics | C | C | None |
| college_economics:val:36 | college_economics | B | B | None |
| electrical_engineer:val:28 | electrical_engineer | C | C | D |
| electrical_engineer:val:5 | electrical_engineer | A | A | None |
| electrical_engineer:val:6 | electrical_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | B |
| environmental_impact_assessment_engineer:val:26 | environmental_impact_assessment_engineer | D | D | None |
| environmental_impact_assessment_engineer:val:29 | environmental_impact_assessment_engineer | B | B | None |
| environmental_impact_assessment_engineer:val:7 | environmental_impact_assessment_engineer | A | A | None |
| teacher_qualification:val:17 | teacher_qualification | B | B | None |
| teacher_qualification:val:18 | teacher_qualification | B | B | None |
| teacher_qualification:val:27 | teacher_qualification | C | C | None |
