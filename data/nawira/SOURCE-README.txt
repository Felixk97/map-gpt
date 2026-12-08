Nawira data, built 25 November 2026, 02:00 Malaysian time
https://nawira.my/open-data/

Every file is a CSV that opens in Excel, Google Sheets or Numbers. Times are Malaysian time.
A new copy is built every hour. A blank cell means too few readings to say.

ROADS: Nawira’s own figures, from phones on the road
roads/roads.csv              One row per stretch of road timed so far (76,021 rows)
roads/road_times.csv         How long each road usually takes, every 15 minutes, by kind of day (184,569 rows)
roads/road_lines.csv         The shape of each road, as WKT for QGIS and other map tools (76,021 rows)
roads/tolls.csv              How long the queue at each toll plaza usually takes, every 15 minutes (6 rows)
roads/fuel_fills.csv         When fuel stations are busiest, from fill-ups phones share (none yet)
roads/traffic_now.csv        Traffic when this copy was built: roads with a reading in the last 20 minutes (none yet)
roads/cities.csv             Each city’s traffic now and its rush hours (11 rows)
roads/city_hours.csv         Each city’s usual traffic every hour, by kind of day (44 rows)
roads/jams_now.csv           The roads jammed when this copy was built (none yet)
roads/rain_traffic.csv       How much slower each city’s roads run while MET Malaysia warns of rain there, against the same hours without a warning (3 rows)
roads/festive_days.csv       Each city’s roads in the days around each festival, against an ordinary day of the same kind, 6 am to 10 pm (23 rows)
roads/festive_roads.csv      The roads slowest against their usual around each festival (10 rows)
roads/trip_ends.csv          Trips that ended at each kind of place, by week, state and city (totals of 50 or more) (none yet)
roads/search_picks.csv       Places picked from a search, by kind, week, state and city (totals of 50 or more) (none yet)
roads/rnr_stops.csv          How long drivers stop at each R&R, from 10 stops counted there (none yet)
roads/rnr_stop_hours.csv     The same by kind of day and the hour drivers got there, from 5 stops in that hour (none yet)
roads/place_visits.csv       Drive-throughs, car washes and EV charging spotted on the road: visits (estimated) and verified (confirmed by drivers), and minutes, from 10 at a place (none yet)
roads/place_visit_hours.csv  The same by kind of day and the hour drivers got there, from 5 visits in that hour (none yet)
roads/drive_through_brands.csv Each brand's share of drive-through visits, once 20 are counted in all (none yet)
roads/junction_misses.csv    Junctions drivers miss most, from 10 misses, with the misses in each hour of the day (none yet)
roads/hard_braking.csv       Where drivers brake hard, from 10 hard brakes, with the brakes in each hour of the day (none yet)
roads/light_waits.csv        How long traffic lights hold drivers up, from 10 passes, with the passes in each hour of the day (7 rows)
roads/road_feel.csv          Bumps and potholes phones felt, once felt in 3 separate hours on 2 days or more (19 rows)
roads/turn_backs.csv         Where drivers turn round on the road, from 10 turn backs, with the turn backs in each hour of the day (none yet)
roads/no_signal.csv          Where mobile data drops on the road, as 500 m squares, from 5 drives without data through one (none yet)
roads/road_issues.csv        Potholes and roadworks drivers report, from 2 drivers who saw one, with how long each lasted (2 rows)
roads/floods.csv             Flooded roads: flood reports a second driver saw, and spots 3 trips turned back from within an hour while MET warned of rain in that state, with how long each lasted (none yet)

Reading the road figures:
  times      1.00 is as quick as the road when it is empty. 1.50 takes half as long again,
             2.00 twice as long. Under 1.00 is quicker than the empty-road time we start
             from. The time columns in road_times.csv hold these.
  day        Monday to Thursday, Friday, Saturday, or Sunday or public holiday.
  readings   How many drives a figure comes from. Older drives count for less, so it can
             have decimals.
  vs_quiet   In traffic_now.csv: the time now against the same road when it is quiet.
             2.00 or more is marked as jammed.
  key        The road’s id, the same in every file and in the API.
  stops      In the R&R files: cars that turned off into the R&R and stayed 3 minutes or more,
             up to 3 hours. median_min is the middle stop: half are shorter, half longer.
  misses     In junction_misses.csv: cars that left their route just after the turn, then
             did not stop at a station or R&R. heading is the way they were going, degrees
             from north: each way into a junction is its own row.
  hard_brakes  In hard_braking.csv: cars that slowed by 3 m/s² or more on average (about
             0.3 g) over 1.5 to 3 seconds, from 30 km/h or faster. lat and lon are where
             braking began. The usual speeds are in bands of 10 km/h: 60 is 60 to 69.
  passes     In light_waits.csv: cars that drove through the light on their route, the way
             heading says. stopped_share is the share that stopped; usual_wait_s the usual
             wait of those that did, from the first stop to the green that took them through;
             cycle_s the usual time between two greens, once 3 passes saw one.
  hours      In road_feel.csv: the separate hours phones felt the spot in, on how many
             days. A bump is a smooth rise and fall (a speed hump), a pothole a sharp
             bang. A spot goes 60 days after it was last felt: a pothole gets mended.
  turn_backs In turn_backs.csv: cars following their route at 20 km/h or more that turned
             round within a minute and 150 m and drove back, where the route did not say
             to. Many at one spot often means a closed, flooded or blocked road ahead.
             The spots probably closed right now are in the API only.
  stretches  In no_signal.csv: drives that lost mobile data for 200 m to 30 km through the
             square. Only where data was lost and came back are known, so the way between
             is the straight line; a road that winds more counts only at its two ends.

TOLL FARES: copied from the highway operators, for the highways that publish their fares
roads/toll_fares.csv         The fare at each toll plaza on an open highway, by vehicle class, with how many drivers confirmed it (343 rows)
roads/toll_lane_answers.csv  Which lane drivers say they used at each toll plaza, by payment, from 5 answers one way through (none yet)
roads/toll_fares_closed.csv  Entry to exit fares on closed highways that publish them: SKVE with WCE, and SDE (460 rows)
  class      1 cars, 2 vans and lorries with two axles, 3 lorries with three axles or more,
             4 taxis, 5 buses.
  source     Where the amount was copied from: mostly the operator’s own page, a news report
             where the operator publishes none. effective is the date the source gives.
  verified   yes once a person has checked the amount against its source. None has been yet.
  PLUS highways are not here: their fares come from PLUS’s own calculator, which is not ours
  to publish. Plaza positions are from Lembaga Lebuhraya Malaysia, or OpenStreetMap.

PUBLIC TRANSPORT, WEATHER AND TRAVEL: public data from data.gov.my, kept as published
transit/stops.csv            Every rail and bus stop in the timetables (16,704 rows)
transit/routes.csv           Every line and bus route (426 rows)
transit/ridership.csv        Trips taken each day on each line and bus network (2,861 rows)
transit/bus_waits.csv        How far apart each route’s buses come, the usual wait, and the gap the timetable promises, by day and hour (worked out by Nawira) (6,852 rows)
weather/warnings.csv         MET Malaysia weather warnings in force when this copy was built (5 rows)
weather/forecast.csv         The forecast for each town and district, in English and Malay (2,640 rows)
weather/earthquakes.csv      Earthquakes MET Malaysia reported, with the distance to the nearest Malaysian place (938 rows)
travel/arrivals.csv          Foreign visitors arriving each month, by country (ALL is every country) (14,070 rows)
travel/arrivals_by_state.csv The same, by the state they arrived in (64,607 rows)
travel/new_vehicles.csv      New vehicles registered each month, by type and fuel (all_types and all_fuels are totals) (10,910 rows)
Full timetables (GTFS) come from data.gov.my: https://developer.data.gov.my/realtime-api/gtfs-static

CALENDAR: holidays as the government lists them
calendar/public_holidays.csv Public holidays, federal and state, one row per state (Prime Minister’s Department) (596 rows)
calendar/school_holidays.csv School breaks and the extra festive days off, one row per state (Ministry of Education) (157 rows)
  tentative  yes: the date follows the sighting of the moon or the Hindu calendar, and can move.
  Replacement days, when a holiday falls on a weekend, are announced separately and are not here.

MAP: from OpenStreetMap, as Nawira uses it
map/speed_cameras.csv        Speed cameras, with the limit where it is mapped (65 rows)
map/rest_areas.csv           R&Rs and rest areas (364 rows)
map/highway_exits.csv        Highway exits and their numbers (928 rows)
map/fuel_stations.csv        Fuel stations (3,460 rows)
map/traffic_lights.csv       Traffic lights (12,845 rows)
map/landmarks.csv            Fast food, convenience shops, malls, hospitals and stations (6,278 rows)
map/places_of_worship.csv    Mosques, churches and temples (9,711 rows)
map/sights.csv               Water towers, playgrounds and lakes (5,084 rows)
map/bridges.csv              Bridges on main roads (8,585 rows)
map/toll_booths.csv          Toll booths and how many lanes pass them (471 rows)
map/attractions.csv          Attractions, museums, galleries, theme parks, zoos and viewpoints (1,843 rows)
map/beaches.csv              Beaches (662 rows)
map/ferry_jetties.csv        Ferry jetties and terminals (309 rows)
map/airports.csv             Airports and airstrips, with their codes (65 rows)
map/hospitals_and_clinics.csv Hospitals and clinics (3,282 rows)
map/drive_throughs_and_car_washes.csv Drive-throughs, outlets of brands that often have one, and car washes (1,927 rows)
map/ev_chargers.csv          EV charging stations (225 rows)
map/car_parks.csv            Named car parks, and park-and-ride (758 rows)
map/humps_and_traffic_calming.csv Road humps and other traffic calming, by kind (25,891 rows)
map/roundabouts.csv          Roundabouts, by OpenStreetMap way id (5,302 rows)
map/speed_limits.csv         Signed speed limits mapped on OpenStreetMap, with each road as WKT; roads with none mapped are left out (33,098 rows)

LICENCE
roads/ and map/: Open Database License 1.0, https://opendatacommons.org/licenses/odbl/1-0/
  Name the source: Nawira, © OpenStreetMap contributors
roads/toll_fares*.csv: Open Database License 1.0. Name the source: Nawira, from the highway operators,
  Lembaga Lebuhraya Malaysia, © OpenStreetMap contributors
calendar/: Open Database License 1.0. Name the source: Nawira, from the official holiday lists
transit/, weather/ and travel/: Creative Commons Attribution 4.0, https://creativecommons.org/licenses/by/4.0/
  Name the source: data.gov.my, and the operator, MET Malaysia, Immigration or JPJ
Free to use, share and build on, in paid products too.

This download: 5 a day from one internet address. A new copy is built every hour.
The same data as JSON, and the API with your own key: https://nawira.my/portal/
