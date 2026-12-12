# Tracked objects in low Earth orbit, by type - Data package

This data package contains the data that powers the chart ["Tracked objects in low Earth orbit, by type"](https://ourworldindata.org/grapher/low-earth-orbits-objects?v=1&csvType=full&useColumnShortNames=false) on the Our World in Data website. It was downloaded on December 12, 2026.

### Active Filters

A filtered subset of the full data was downloaded. The following filters were applied:

## CSV structure

Each row is an observation for an entity (usually a country or region) at a timepoint.

- "Entity" — the name of the entity, e.g. "United States".
- "Code" — our internal entity code. For most countries this is the [ISO alpha-3](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-3) code, e.g. "USA"; historical and other non-standard entities get a custom code.
- "Year" or "Day" — the timepoint. Annual data has a "Year" column holding an integer year; otherwise a "Day" column holds a date string in the form "YYYY-MM-DD".
- The final column is the data column — the time series that powers the chart. Downloaded with the "full data" option it corresponds to the time series below; with "only selected data visible in the chart" it is transformed depending on the chart type, so the correspondence may be less direct.


## Metadata.json structure

The .metadata.json file contains metadata about the data package. The "charts" key contains information to recreate the chart, like the title, subtitle etc. The "columns" key contains information about each of the columns in the csv, like the unit, timespan covered, citation for the data etc.

## How we process data at Our World in Data

Our World in Data is almost never the original producer of the data - almost all of the data we use has been compiled by others. If you want to re-use data, it is your responsibility to ensure that you adhere to the sources' license and to credit them correctly. Please note that a single time series may have more than one source - e.g. when we stitch together data from different time periods by different producers or when we calculate per capita metrics using population data from a second source.

Preparing this data involves several processing steps. Depending on the data, this can include standardizing country names and world region definitions, converting units, calculating derived indicators such as per capita measures, as well as adding or adapting metadata such as the name or the description given to an indicator.
[Read about our data pipeline](https://docs.owid.io/projects/etl/).

## Detailed information about the data


### Number of tracked objects in lower Earth orbit
Objects are subtracted from the time series after they have reentered the Earth's atmosphere. Not all objects are tracked: in 2021, the European Space Agency estimated there were more than 130 million space debris objects larger than 1 millimeter.
Last updated: January 8, 2026  
Next expected update: January 2027  
Date range: 1958–2025  
Unit: objects  
Source: United States Space Force (2026) – with major processing by Our World in Data  

#### How to cite this data

United States Space Force (2026) – with major processing by Our World in Data

#### What you should know about this data
- Low Earth orbit is defined by a point of closest approach to Earth below 2,000 kilometers.
- Debris are assigned to the launch date of the original object from which they were separated.


## Sources

These are the sources behind the data in this package. Each time series above names the ones it draws on in its citation.

### United States Space Force – Number of objects in space

This dataset is extracted from Space-Track.org, a website maintained by the 18th Space Defense Squadron of the United States Space Force.

The original data includes information on thousands of space objects tracked over time, including their launch date and decay date (if they have reentered the Earth's atmosphere).

Producer: United States Space Force  
Published: 2026-01-08  
Retrieved on: 2026-01-08  
Retrieved from: https://www.space-track.org/  
License: USSPACECOM Basic SSA Data, redistribution allowed with attribution (https://www.space-track.org/documentation#/odr)  

Citation: United States Space Force – Number of objects in space (2026). 18th Space Defense Squadron.

    