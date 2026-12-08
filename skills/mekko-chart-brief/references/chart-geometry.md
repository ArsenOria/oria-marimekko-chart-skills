# Marimekko chart geometry

Use the Ready JSON report emitted by the data checker. The brief recomputes group, segment and grand totals and calculates all shares from the exact stored amounts.

| Geometry | Formula |
| --- | --- |
| Group width | Group total ÷ grand total |
| Segment height within a column | Cell value ÷ group total |
| Rectangle area | Cell value ÷ grand total |

Keep the given group order and the top-to-bottom segment order. Show group labels, a stable segment legend, and the unit, period, and source. An explicit zero takes no space in the stack and stays visible in the supporting table. The chart brief rounds label percentages half-up to two decimals and uses exact input amounts for the takeaway. Use those exact amounts in a renderer. Cite a tie as a tie when multiple cells share the maximum. [Qlik Mekko chart](https://help.qlik.com/en-US/sense/May2026/Subsystems/Hub/Content/Sense_Hub/Visualizations/Mekko-Chart/mekko-chart.htm) · [Tableau introduction to Marimekko charts](https://www.tableau.com/blog/introduction-marimekko-chart-many-colors-and-many-names-58111)
