# India property atlas

A static page: a map of 36 states and territories and 100 cities and growth corridors, 1 to 30 year price ranges with odds, satellite growth maps, the evidence behind the small 30-year edge, six futures to 2056, where each city stands in its price cycle, a deal calculator and a building calculator.

- `site/` is the page. Serve the folder with any web server and open `index.html`.
- `build/` holds the scripts that merge the collected tables, check the pages and test every control.
- `build/check_builder.py` compares the building calculator with a separate Python model on 300 projects; `build/check_deal.py` does the same for the deal calculator.
- `build/check_machine.py` re-computes the time machine (1,400 rule, date and holding cases, and the "how often did a home win" table) in pandas and compares it with `site/machine.js`.
- `../research/stage_india.py` tests each price-cycle stage on India's own record; `../research/mumbai30.py` works out 35 Mumbai areas from 1997 to 2026.
- `../research/dry_run.py` replays the city rules on past dates with only what was known then.
- `../research/` holds the tests: which facts known in advance ranked cities, how long city leads last, and the rig that scores every candidate signal the same way.

Left out on purpose, because their owners keep the rights: flat prices and rent yields from Knight Frank, CREDAI and Liases Foras, Global Property Guide and Magicbricks, the written city and state pages that quote them, fair values, areas inside cities, and the time machine's city prices. The page runs without them and shows blanks.

## Credits and licences
- State outline: Survey of India, through India Geodata.
- Built-up land 1975 to 2020: European Commission, Joint Research Centre, GHS-BUILT-S R2023A (CC BY 4.0). Water: EC JRC/Google. Land cover: ESA WorldCover 2021 (CC BY 4.0). Heights: Copernicus DEM, (c) DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
- Night lights: made utilizing VIIRS Nighttime Lights (VNL V2.1 and V2.2) produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines (CC BY 4.0).
- Place names: GeoNames (CC BY 4.0).
- City price index: National Housing Bank reports. Jobs, prices and people: MoSPI, RBI, Census of India.

Estimates are odds and ranges, not advice.
