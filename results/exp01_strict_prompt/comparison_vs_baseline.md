# Baseline vs candidate

- baseline: `outputs/exp00_baseline`
- candidate: `outputs/exp01_strict_prompt`
- shared questions: 200
- fixed: 59
- broken: 13
- both wrong: 117

## Fixed cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| accountant:val:10 | accountant | A | D | A |
| accountant:val:2 | accountant | D | None | D |
| accountant:val:29 | accountant | A | None | A |
| accountant:val:35 | accountant | D | None | D |
| accountant:val:42 | accountant | D | None | D |
| art_studies:val:0 | art_studies | A | None | A |
| art_studies:val:13 | art_studies | A | D | A |
| art_studies:val:15 | art_studies | D | None | D |
| art_studies:val:17 | art_studies | A | None | A |
| art_studies:val:21 | art_studies | A | None | A |
| art_studies:val:26 | art_studies | A | None | A |
| art_studies:val:28 | art_studies | A | None | A |
| art_studies:val:4 | art_studies | A | None | A |
| civil_servant:val:18 | civil_servant | D | None | D |
| civil_servant:val:19 | civil_servant | D | None | D |
| civil_servant:val:28 | civil_servant | D | None | D |
| civil_servant:val:35 | civil_servant | B | None | B |
| civil_servant:val:46 | civil_servant | D | B | D |
| civil_servant:val:6 | civil_servant | D | None | D |
| college_economics:val:10 | college_economics | A | None | A |
| college_economics:val:11 | college_economics | B | None | B |
| college_economics:val:16 | college_economics | A | C | A |
| college_economics:val:19 | college_economics | A | C | A |
| college_economics:val:21 | college_economics | A | None | A |
| college_economics:val:23 | college_economics | A | None | A |
| college_economics:val:39 | college_economics | A | None | A |
| college_economics:val:44 | college_economics | A | None | A |
| college_economics:val:52 | college_economics | B | None | B |
| college_economics:val:6 | college_economics | D | None | D |
| college_programming:val:1 | college_programming | C | A | C |
| college_programming:val:13 | college_programming | B | None | B |
| college_programming:val:17 | college_programming | A | D | A |
| college_programming:val:2 | college_programming | B | None | B |
| college_programming:val:21 | college_programming | D | None | D |
| college_programming:val:22 | college_programming | B | None | B |
| college_programming:val:23 | college_programming | A | B | A |
| college_programming:val:26 | college_programming | A | None | A |
| college_programming:val:31 | college_programming | A | None | A |
| college_programming:val:36 | college_programming | A | B | A |
| electrical_engineer:val:16 | electrical_engineer | D | C | D |
| electrical_engineer:val:22 | electrical_engineer | A | None | A |
| electrical_engineer:val:24 | electrical_engineer | A | None | A |
| electrical_engineer:val:30 | electrical_engineer | D | None | D |
| electrical_engineer:val:34 | electrical_engineer | D | None | D |
| environmental_impact_assessment_engineer:val:12 | environmental_impact_assessment_engineer | D | None | D |
| environmental_impact_assessment_engineer:val:13 | environmental_impact_assessment_engineer | A | None | A |
| environmental_impact_assessment_engineer:val:14 | environmental_impact_assessment_engineer | A | None | A |
| environmental_impact_assessment_engineer:val:22 | environmental_impact_assessment_engineer | B | None | B |
| environmental_impact_assessment_engineer:val:27 | environmental_impact_assessment_engineer | D | B | D |
| teacher_qualification:val:0 | teacher_qualification | C | None | C |
| teacher_qualification:val:13 | teacher_qualification | C | None | C |
| teacher_qualification:val:14 | teacher_qualification | D | None | D |
| teacher_qualification:val:16 | teacher_qualification | A | None | A |
| teacher_qualification:val:20 | teacher_qualification | A | B | A |
| teacher_qualification:val:23 | teacher_qualification | D | None | D |
| teacher_qualification:val:26 | teacher_qualification | B | None | B |
| teacher_qualification:val:30 | teacher_qualification | C | None | C |
| teacher_qualification:val:40 | teacher_qualification | B | D | B |
| teacher_qualification:val:6 | teacher_qualification | D | C | D |

## Broken cases

| sample_id | subject | reference | baseline | candidate |
|---|---|---|---|---|
| art_studies:val:10 | art_studies | C | C | A |
| art_studies:val:25 | art_studies | B | B | A |
| college_economics:val:20 | college_economics | C | C | A |
| college_economics:val:36 | college_economics | B | B | A |
| college_programming:val:0 | college_programming | B | B | A |
| electrical_engineer:val:28 | electrical_engineer | C | C | A |
| electrical_engineer:val:6 | electrical_engineer | C | C | A |
| environmental_impact_assessment_engineer:val:10 | environmental_impact_assessment_engineer | C | C | D |
| environmental_impact_assessment_engineer:val:15 | environmental_impact_assessment_engineer | C | C | A |
| environmental_impact_assessment_engineer:val:21 | environmental_impact_assessment_engineer | B | B | A |
| environmental_impact_assessment_engineer:val:8 | environmental_impact_assessment_engineer | A | A | D |
| teacher_qualification:val:18 | teacher_qualification | B | B | A |
| teacher_qualification:val:27 | teacher_qualification | C | C | A |
