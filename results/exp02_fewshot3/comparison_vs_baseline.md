# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/exp02_fewshot3`
- shared questions: 200
- fixed: 17
- broken: 19
- both wrong: 159

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:1 | accountant | C | None | C |
| accountant:val:28 | accountant | B | D | B |
| accountant:val:30 | accountant | D | None | D |
| accountant:val:40 | accountant | D | C | D |
| college_economics:val:44 | college_economics | A | None | A |
| college_economics:val:52 | college_economics | B | None | B |
| college_programming:val:2 | college_programming | B | None | B |
| electrical_engineer:val:11 | electrical_engineer | C | D | C |
| electrical_engineer:val:13 | electrical_engineer | A | B | A |
| electrical_engineer:val:24 | electrical_engineer | A | None | A |
| environmental_impact_assessment_engineer:val:1 | environmental_impact_assessment_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:11 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:13 | environmental_impact_assessment_engineer | A | None | A |
| environmental_impact_assessment_engineer:val:19 | environmental_impact_assessment_engineer | C | None | C |
| environmental_impact_assessment_engineer:val:4 | environmental_impact_assessment_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:9 | environmental_impact_assessment_engineer | C | None | C |
| teacher_qualification:val:20 | teacher_qualification | A | B | A |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| art_studies:val:10 | art_studies | C | C | None |
| art_studies:val:25 | art_studies | B | B | None |
| art_studies:val:6 | art_studies | A | A | None |
| civil_servant:val:14 | civil_servant | D | D | None |
| college_economics:val:20 | college_economics | C | C | None |
| college_economics:val:26 | college_economics | A | A | None |
| college_economics:val:28 | college_economics | D | D | None |
| college_economics:val:36 | college_economics | B | B | None |
| college_programming:val:0 | college_programming | B | B | C |
| electrical_engineer:val:28 | electrical_engineer | C | C | None |
| electrical_engineer:val:5 | electrical_engineer | A | A | None |
| electrical_engineer:val:6 | electrical_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:10 | environmental_impact_assessment_engineer | C | C | D |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | None |
| environmental_impact_assessment_engineer:val:26 | environmental_impact_assessment_engineer | D | D | A |
| environmental_impact_assessment_engineer:val:29 | environmental_impact_assessment_engineer | B | B | None |
| teacher_qualification:val:17 | teacher_qualification | B | B | None |
| teacher_qualification:val:18 | teacher_qualification | B | B | None |
| teacher_qualification:val:27 | teacher_qualification | C | C | None |
