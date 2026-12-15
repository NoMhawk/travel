"""Numbered places for each area page's map (Dec 2026).

Each place: (name, lat, lng, label side, when, note, photo or None, day number).
Positions are approximate. The day number links the card to that day below.
"""

S = "sydney-blue-mountains/"
T = "tasmania/"
G = "gold-coast-byron/"
K = "sunshine-coast-kgari/"
W = "whitsundays/"
M = "magnetic-island-cairns-port-douglas/"

PLACES = {
    "sydney": [
        ("Bondi to Coogee walk", -33.8915, 151.2767, "right", "26 May", "12 km for me in the rain. Very pretty, especially the cemetery by the sea.", S + "bondi-ocean-pool.jpg", 8),
        ("Watsons Bay and The Gap", -33.8443, 151.2853, "right", "30 May", "A clear blue day walking the cliffs, with views back to the city.", S + "the-gap-cliffs.jpg", 10),
        ("Harbour Bridge, BridgeClimb and Luna Park", -33.8523, 151.2108, "left", "31 May and 1 June", "The BridgeClimb during Vivid was very good. Walk over the bridge to Luna Park for the views.", S + "harbour-bridge-from-below.jpg", 11),
        ("Manly", -33.7969, 151.2878, "right", "18 and 21 March, 29 May", "Beach walks, and a night out with family.", S + "northern-beaches-rock-pool.jpg", 2),
        ("Curl Curl", -33.7712, 151.2950, "right", "18 March and 29 May", "Waves crashing against the rocks.", None, 2),
        ("Palm Beach", -33.5960, 151.3240, "right", "20 March", "A beach walk and lobster rolls. Dogs aren't allowed up to the lighthouse.", None, 4),
        ("St Ives bush walk", -33.7300, 151.1700, "left", "23 March", "4 hours following the river down to the old pipeline. I saw two people.", S + "bush-walk-river-cascade.jpg", 7),
    ],
    "hobart-bruny-mt-field": [
        ("Bruny Island: the Neck", -43.2760, 147.3550, "right", "29 March", "Ferry from Kettering, then drive the island. Worth it, by car.", T + "bruny-the-neck.jpg", 2),
        ("Cape Bruny lighthouse", -43.4930, 147.1450, "left", "29 March", "I drove to the furthest point first and worked my way back.", T + "bruny-lighthouse.jpg", 2),
        ("Adventure Bay", -43.3580, 147.3300, "right", "29 March", "A hike around the point to the top of a cliff.", None, 2),
        ("Mt Field: Russell Falls", -42.6740, 146.7140, "right", "6 April", "2 hours walking to three waterfalls and some huge trees. Worth it.", T + "russell-falls.jpg", 3),
        ("Mount Wellington", -42.8960, 147.2370, "left", "6 April", "Impressive, but busy. An hour is plenty.", T + "mount-wellington-view.jpg", 3),
        ("Royal Tasmanian Botanical Gardens", -42.8650, 147.3330, "right", "8 April", "A couple of hours on the last morning.", T + "botanical-gardens.jpg", 5),
    ],
    "tasman-peninsula-port-arthur": [
        ("Tessellated Pavement", -43.0350, 147.9320, "right", "30 March", "A wander after breakfast.", None, 1),
        ("Fortescue Bay sea kayaking", -43.1300, 147.9600, "right", "30 March", "4 hours, over 8 miles, sea lions and amazing views. A perfect day.", T + "tasman-cliffs-kayaks.jpg", 1),
        ("Port Arthur Historic Site", -43.1470, 147.8510, "left", "31 March", "Be there when the doors open and you'll have it to yourself.", T + "port-arthur-church.jpg", 2),
    ],
    "freycinet-bay-of-fires": [
        ("Wineglass Bay", -42.1650, 148.3000, "right", "31 March", "Steps up to the lookout (epic), down to the beach, then the 8 km long way back.", T + "wineglass-bay-lookout.jpg", 1),
        ("Bay of Fires", -41.2300, 148.3000, "right", "1 April", "The orange rocks and sandy beaches. Give it two nights, not one.", T + "bay-of-fires-orange-rocks.jpg", 2),
        ("Eddystone Point lighthouse", -40.9930, 148.3480, "left", "1 April", "Hours on gravel roads for lighthouses and black rocks.", None, 2),
    ],
    "launceston-cradle-mountain": [
        ("Hollybank", -41.3380, 147.2390, "right", "2 April", "A Segway tour. The zipline didn't run. Skip it.", None, 1),
        ("Promised Land", -41.4460, 146.4270, "right", "2 April", "The AAA Granary cottage, my base for Cradle Mountain.", T + "promised-land-paddock.jpg", 1),
        ("Dove Lake and Marions Lookout", -41.6500, 145.9550, "left", "3 April", "Absolutely stunning, with sleet and snow at the top. Worth the risk, even in poor weather.", T + "cradle-boardwalk.jpg", 2),
    ],
    "strahan-west-coast": [
        ("Hellyer Gorge", -41.2700, 145.6200, "right", "4 April", "I found the gorge but never found the rope bridge.", None, 1),
        ("Montezuma Falls", -41.8580, 145.4500, "right", "4 April", "Lush, about 3 hours, with a rope bridge. Worth doing.", T + "montezuma-falls.jpg", 1),
        ("Iron Blow and Horsetail Falls", -42.0750, 145.6000, "right", "4 April", "Both pretty impressive.", T + "iron-blow-mine.jpg", 1),
        ("Strahan", -42.1530, 145.3270, "left", "4 and 5 April", "My base for the cruise.", None, 2),
        ("Gordon River and Sarah Island", -42.3880, 145.4500, "right", "5 April", "A 6-hour cruise with a rainforest walk. Very pretty, and a good rest day.", T + "gordon-river.jpg", 2),
    ],
    "gold-coast": [
        ("Coolangatta", -28.1670, 153.5380, "right", "8 and 9 April", "A long beach walk with stops at four bars. A really nice day.", G + "gold-coast-southern-beaches.jpg", 2),
        ("Surfers Paradise", -28.0020, 153.4300, "right", "10 to 12 April", "Surf, lunches out, and an evening wander.", None, 3),
        ("SeaWorld", -27.9570, 153.4250, "right", "13 April", "Big rides and lots of shows. A mega day, and I'd go again.", G + "seaworld-aquarium.jpg", 4),
        ("Jetski Safaris", -27.9700, 153.4150, "left", "14 April", "Very good, and I'd definitely go again.", None, 5),
    ],
    "byron-bay": [
        ("The Pass and Main Beach", -28.6370, 153.6270, "right", "16, 19 and 20 April", "Surfing The Pass, and sea kayaking with more than 30 dolphins.", G + "byron-beach-headland.jpg", 5),
        ("Julian Rocks", -28.6110, 153.6280, "right", "17 April", "A dive with over 20 leopard sharks, a grey nurse shark and a turtle.", None, 2),
        ("Broken Head", -28.7100, 153.6170, "right", "18 April", "The last stop on the Behind The Bay tour.", G + "byron-rocky-headland.jpg", 3),
        ("Killen Falls", -28.7460, 153.4970, "left", "18 April", "You can swim at the bottom and stand under the falls.", G + "killen-falls.jpg", 3),
        ("Nimbin and the hinterland", -28.5960, 153.2230, "right", "21 April", "A hire car day inland, via a couple of waterfalls.", G + "hinterland-waterfall.jpg", 6),
    ],
    "brisbane": [
        ("Brisbane city centre", -27.4680, 153.0230, "right", "22 April and 3 May", "A stop between places. Coaches arrive at Roma Street.", "sunshine-coast-kgari/brisbane-city-hall.jpg", 1),
    ],
    "sunshine-coast-noosa": [
        ("Maroochydore and Alexandra Headland", -26.6720, 153.1050, "right", "23 to 26 April", "Beach walks and a rainy weekend with a friend.", G + "sunshine-coast-rocks.jpg", 2),
        ("Noosa National Park coastal walk", -26.3840, 153.1010, "right", "30 April", "A lovely hike along the coast and through rainforest.", K + "noosa-national-park-bay.jpg", 4),
        ("Noosa Main Beach", -26.3870, 153.0880, "left", "1 May", "Stand-up paddle surfing from a hire stand on the sand.", K + "noosa-main-beach-overcast.jpg", 5),
        ("Noosa Everglades", -26.2400, 153.0100, "right", "2 May", "A kayak tour with Kanu Kapers, in the rain.", K + "noosa-everglades-kayak.jpg", 6),
    ],
    "kgari": [
        ("Maheno shipwreck", -25.2640, 153.2300, "right", "28 April", "At sunset on the way back, and we had it all to ourselves.", K + "cover-kgari-maheno-wreck.jpg", 2),
        ("Champagne Pools", -24.9980, 153.3420, "right", "28 April", "In the north of the island.", K + "kgari-champagne-pools.jpg", 2),
        ("Lake McKenzie (Boorangoora)", -25.4470, 153.0540, "left", "29 April", "I think this was the lake on day 3: clear water and white sand.", K + "kgari-lake-day-3.jpg", 3),
    ],
    "whitsundays": [
        ("Airlie Beach", -20.2680, 148.7180, "left", "4 to 12 May", "My base: sunrise walks, the lagoon and the marina.", W + "airlie-beach-sunrise.jpg", 2),
        ("Hook Island mooring", -20.1400, 148.9400, "right", "5 and 6 May", "The first night on the Power Play catamaran.", W + "sunrise-hook-island.jpg", 2),
        ("Hill Inlet", -20.2620, 149.0330, "right", "6 May", "The lookout on a grey day. The colours were disappointing.", W + "hill-inlet-grey-day.jpg", 3),
        ("Whitehaven Beach", -20.2880, 149.0400, "bottom", "10 May", "By fast boat (Ocean Explorer) after Viper was cancelled.", W + "whitehaven-sand-path.jpg", 7),
        ("Daydream and South Molle", -20.2580, 148.8200, "bottom", "11 May", "The Two Island Safari jetski tour.", W + "jetski-island-view.jpg", 8),
    ],
    "magnetic-island-mission-beach": [
        ("Magnetic Island", -19.1450, 146.8400, "right", "12 to 14 May", "Koalas, rock-wallabies and 26,000 steps.", M + "magnetic-koala.jpg", 2),
        ("Townsville", -19.2590, 146.8170, "left", "12 and 14 May", "Train in, ferry across, then the Premier bus south.", None, 1),
        ("Mission Beach", -17.8700, 146.1060, "right", "14 to 16 May", "A rain day, rock-wallabies at sunrise and a soggy cassowary hunt.", M + "mission-beach-storm.jpg", 4),
        ("Dunk Island", -17.9400, 146.1500, "right", "15 May", "The reef trip was cancelled by the weather.", None, 4),
        ("Tully River rafting", -17.7700, 145.6500, "left", "16 May", "Ace, and it still ran after heavy rain.", None, 5),
    ],
    "cairns": [
        ("Cairns Esplanade", -16.9200, 145.7780, "left", "16 to 20 May", "My base, at the Abbott Boutique Hotel.", M + "cairns-esplanade-dusk.jpg", 1),
        ("Fitzroy Island", -16.9330, 146.0000, "right", "17 May", "Murky water from an algae bloom on the day.", M + "fitzroy-island-beach.jpg", 2),
        ("Green Island", -16.7590, 145.9730, "right", "17 May", "Clear water, the second stop that day.", M + "green-island-clear-water.jpg", 2),
        ("Kuranda", -16.8190, 145.6380, "left", "18 May", "The scenic railway up, then the Skyrail down.", None, 3),
        ("Hartley's crocodile park", -16.6520, 145.5560, "left", "18 May", "The afternoon half of the Kuranda tour.", None, 3),
        ("Outer reef dives", -16.7300, 146.2500, "left", "19 May", "3 dives from Silverswift: a huge loggerhead turtle, sharks and rays.", M + "outer-reef-open-water.jpg", 4),
        ("Crystal Cascades canyoning", -16.9600, 145.6800, "left", "20 May", "Jumps, slides down waterfalls and a bit of abseiling. Great fun.", None, 5),
    ],
    "port-douglas-daintree": [
        ("Wildlife Habitat", -16.4960, 145.4570, "left", "21 May", "A few hours with the animals and the keeper talks.", M + "wildlife-habitat-crocodile.jpg", 2),
        ("Four Mile Beach", -16.4970, 145.4680, "right", "21 and 25 May", "Sunrise, and the walk back to the motel.", M + "four-mile-beach-sunrise.jpg", 2),
        ("Mossman Gorge", -16.4720, 145.3320, "left", "22 May", "A short walk to the river with Tony's Tropical Tours.", M + "mossman-gorge.jpg", 3),
        ("Daintree River", -16.2900, 145.3930, "right", "22 May", "A river trip spotting crocodiles.", M + "daintree-river-crocodile.jpg", 3),
        ("Agincourt Reefs", -15.9900, 145.8300, "left", "24 May", "The Silversonic outer reef trip.", M + "reef-trip-island.jpg", 5),
    ],
}
