# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/exp04_vote3`
- shared questions: 200
- fixed: 30
- broken: 12
- both wrong: 146

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:1 | accountant | C | None | C |
| accountant:val:2 | accountant | D | None | D |
| accountant:val:29 | accountant | A | None | A |
| accountant:val:35 | accountant | D | None | D |
| accountant:val:8 | accountant | B | None | B |
| art_studies:val:15 | art_studies | D | None | D |
| art_studies:val:17 | art_studies | A | None | A |
| art_studies:val:21 | art_studies | A | None | A |
| art_studies:val:4 | art_studies | A | None | A |
| art_studies:val:5 | art_studies | C | None | C |
| civil_servant:val:11 | civil_servant | C | None | C |
| college_economics:val:16 | college_economics | A | C | A |
| college_economics:val:21 | college_economics | A | None | A |
| college_economics:val:44 | college_economics | A | None | A |
| college_economics:val:46 | college_economics | B | None | B |
| college_economics:val:52 | college_economics | B | None | B |
| college_programming:val:31 | college_programming | A | None | A |
| college_programming:val:34 | college_programming | B | None | B |
| college_programming:val:5 | college_programming | C | None | C |
| electrical_engineer:val:12 | electrical_engineer | A | None | A |
| electrical_engineer:val:13 | electrical_engineer | A | B | A |
| electrical_engineer:val:24 | electrical_engineer | A | None | A |
| electrical_engineer:val:25 | electrical_engineer | D | None | D |
| electrical_engineer:val:33 | electrical_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:16 | environmental_impact_assessment_engineer | D | None | D |
| environmental_impact_assessment_engineer:val:19 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:4 | environmental_impact_assessment_engineer | B | None | B |
| teacher_qualification:val:20 | teacher_qualification | A | B | A |
| teacher_qualification:val:24 | teacher_qualification | B | None | B |
| teacher_qualification:val:6 | teacher_qualification | D | C | D |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| art_studies:val:10 | art_studies | C | C | A |
| college_economics:val:36 | college_economics | B | B | None |
| electrical_engineer:val:28 | electrical_engineer | C | C | A |
| electrical_engineer:val:5 | electrical_engineer | A | A | D |
| electrical_engineer:val:6 | electrical_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:21 | environmental_impact_assessment_engineer | B | B | D |
| environmental_impact_assessment_engineer:val:26 | environmental_impact_assessment_engineer | D | D | None |
| environmental_impact_assessment_engineer:val:29 | environmental_impact_assessment_engineer | B | B | A |
| teacher_qualification:val:17 | teacher_qualification | B | B | A |
| teacher_qualification:val:18 | teacher_qualification | B | B | C |
| teacher_qualification:val:3 | teacher_qualification | A | A | D |
