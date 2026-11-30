# Sources behind the poster figures

Removed from the poster footers on request. Keep a printed copy at the stand in case an evaluator asks.

| Claim on the posters | Source |
|---|---|
| About 25% of India's electricity used in homes (2024-25); residential use 256 TWh (2016-17) to 409 TWh (2024-25), shown as "60% more"; survey of 4,321 households in 20 states; 65% aware of energy-saving appliances, 2% consistently put efficiency first | CLASP and Bureau of Energy Efficiency, *Residential Energy Consumption Patterns and Appliance Ownership in India: Insights from a 2024 Household Survey*, 2026: https://beeindia.gov.in/WriteReadData/L45218/2878513814676762.pdf |
| 5-15% savings with direct feedback (results vary) | S. Darby, *The effectiveness of feedback on energy consumption*, 2006. Figure as quoted in later literature; open the report before the evaluation |
| Non-intrusive load monitoring | G. W. Hart, *Proceedings of the IEEE* 80(12), 1992 |
| REDD dataset | Kolter and Johnson, 2011 |
| iAWE, a Delhi home, 73 days | Batra et al., *BuildSys* 2013: https://nipunbatra.github.io/papers/2013/buildsys_2013.pdf |
| Neural NILM | Kelly and Knottenbelt, *BuildSys* 2015 |
| Circuit-level monitors | Emporia Vue installation guide |
| Sense limited to North American split-phase | Sense help centre and solar installation guide |
| Parts, prices (23 Nov 2026), design decisions, 2.7 GB a day | `../findings/` and `../README.md` |
| CT within about 2% from 0.5 A | One unit tested by OpenEnergyMonitor |
| "A 4° skew under-reads motor loads by up to 12%" | Calculated: cos(64°)/cos(60°) − 1 = −12.3% at power factor 0.5; not measured |
| Cloud, phone or edge for the classifier | `../findings/dsp-ml-event-detection.md`, sections 4 and 5 |
| Model families (classical ML, deep learning, FHMM) | `../findings/dsp-ml-event-detection.md`, section 4 |
