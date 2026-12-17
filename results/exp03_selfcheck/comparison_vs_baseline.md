# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/exp03_selfcheck`
- shared questions: 200
- fixed: 23
- broken: 15
- both wrong: 153

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:1 | accountant | C | None | C |
| accountant:val:11 | accountant | D | None | D |
| accountant:val:2 | accountant | D | None | D |
| art_studies:val:2 | art_studies | C | B | C |
| art_studies:val:5 | art_studies | C | None | C |
| civil_servant:val:13 | civil_servant | A | D | A |
| civil_servant:val:17 | civil_servant | B | None | B |
| civil_servant:val:18 | civil_servant | D | None | D |
| civil_servant:val:34 | civil_servant | B | None | B |
| civil_servant:val:35 | civil_servant | B | None | B |
| college_economics:val:21 | college_economics | A | None | A |
| college_economics:val:52 | college_economics | B | None | B |
| college_programming:val:21 | college_programming | D | None | D |
| electrical_engineer:val:12 | electrical_engineer | A | None | A |
| electrical_engineer:val:32 | electrical_engineer | B | A | B |
| electrical_engineer:val:33 | electrical_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:19 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:2 | environmental_impact_assessment_engineer | D | None | D |
| teacher_qualification:val:0 | teacher_qualification | C | None | C |
| teacher_qualification:val:16 | teacher_qualification | A | None | A |
| teacher_qualification:val:23 | teacher_qualification | D | None | D |
| teacher_qualification:val:31 | teacher_qualification | B | None | B |
| teacher_qualification:val:33 | teacher_qualification | C | None | C |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:0 | accountant | D | D | C |
| art_studies:val:25 | art_studies | B | B | D |
| art_studies:val:6 | art_studies | A | A | None |
| civil_servant:val:14 | civil_servant | D | D | None |
| college_economics:val:20 | college_economics | C | C | None |
| college_economics:val:26 | college_economics | A | A | None |
| college_programming:val:0 | college_programming | B | B | None |
| electrical_engineer:val:5 | electrical_engineer | A | A | None |
| environmental_impact_assessment_engineer:val:10 | environmental_impact_assessment_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:21 | environmental_impact_assessment_engineer | B | B | None |
| environmental_impact_assessment_engineer:val:29 | environmental_impact_assessment_engineer | B | B | None |
| environmental_impact_assessment_engineer:val:8 | environmental_impact_assessment_engineer | A | A | None |
| teacher_qualification:val:27 | teacher_qualification | C | C | None |
| teacher_qualification:val:3 | teacher_qualification | A | A | D |
