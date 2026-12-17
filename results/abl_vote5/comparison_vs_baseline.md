# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/abl_vote5`
- shared questions: 200
- fixed: 48
- broken: 9
- both wrong: 128

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:1 | accountant | C | None | C |
| accountant:val:11 | accountant | D | None | D |
| accountant:val:18 | accountant | C | None | C |
| accountant:val:2 | accountant | D | None | D |
| accountant:val:28 | accountant | B | D | B |
| accountant:val:29 | accountant | A | None | A |
| accountant:val:30 | accountant | D | None | D |
| accountant:val:4 | accountant | C | None | C |
| accountant:val:40 | accountant | D | C | D |
| accountant:val:41 | accountant | A | None | A |
| accountant:val:8 | accountant | B | None | B |
| art_studies:val:15 | art_studies | D | None | D |
| art_studies:val:16 | art_studies | B | C | B |
| art_studies:val:17 | art_studies | A | None | A |
| art_studies:val:32 | art_studies | B | D | B |
| art_studies:val:4 | art_studies | A | None | A |
| civil_servant:val:19 | civil_servant | D | None | D |
| civil_servant:val:35 | civil_servant | B | None | B |
| college_economics:val:11 | college_economics | B | None | B |
| college_economics:val:19 | college_economics | A | C | A |
| college_economics:val:21 | college_economics | A | None | A |
| college_economics:val:44 | college_economics | A | None | A |
| college_economics:val:46 | college_economics | B | None | B |
| college_economics:val:48 | college_economics | D | None | D |
| college_economics:val:52 | college_economics | B | None | B |
| college_economics:val:7 | college_economics | C | None | C |
| college_programming:val:11 | college_programming | D | None | D |
| college_programming:val:15 | college_programming | D | None | D |
| college_programming:val:21 | college_programming | D | None | D |
| college_programming:val:31 | college_programming | A | None | A |
| college_programming:val:34 | college_programming | B | None | B |
| college_programming:val:36 | college_programming | A | B | A |
| college_programming:val:5 | college_programming | C | None | C |
| electrical_engineer:val:13 | electrical_engineer | A | B | A |
| electrical_engineer:val:16 | electrical_engineer | D | C | D |
| electrical_engineer:val:22 | electrical_engineer | A | None | A |
| electrical_engineer:val:35 | electrical_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:11 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:16 | environmental_impact_assessment_engineer | D | None | D |
| environmental_impact_assessment_engineer:val:19 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:20 | environmental_impact_assessment_engineer | C | A | C |
| environmental_impact_assessment_engineer:val:22 | environmental_impact_assessment_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:4 | environmental_impact_assessment_engineer | B | None | B |
| teacher_qualification:val:24 | teacher_qualification | B | None | B |
| teacher_qualification:val:31 | teacher_qualification | B | None | B |
| teacher_qualification:val:33 | teacher_qualification | C | None | C |
| teacher_qualification:val:37 | teacher_qualification | C | None | C |
| teacher_qualification:val:42 | teacher_qualification | A | None | A |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| art_studies:val:10 | art_studies | C | C | None |
| college_programming:val:0 | college_programming | B | B | C |
| electrical_engineer:val:28 | electrical_engineer | C | C | B |
| electrical_engineer:val:5 | electrical_engineer | A | A | B |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | B |
| environmental_impact_assessment_engineer:val:21 | environmental_impact_assessment_engineer | B | B | D |
| environmental_impact_assessment_engineer:val:7 | environmental_impact_assessment_engineer | A | A | C |
| environmental_impact_assessment_engineer:val:8 | environmental_impact_assessment_engineer | A | A | B |
| teacher_qualification:val:18 | teacher_qualification | B | B | None |
