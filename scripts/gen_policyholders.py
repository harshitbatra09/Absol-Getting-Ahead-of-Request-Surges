import pandas as pd

cities = [
    # ── Japan (35 cities — Tohoku/Ring of Fire coverage) ──────────────────
    ('Tokyo','Japan',35.68,139.69,4200),
    ('Yokohama','Japan',35.44,139.64,1100),
    ('Kawasaki','Japan',35.52,139.72,800),
    ('Saitama','Japan',35.86,139.65,750),
    ('Chiba','Japan',35.61,140.12,600),
    ('Osaka','Japan',34.69,135.50,2100),
    ('Kobe','Japan',34.69,135.19,700),
    ('Kyoto','Japan',35.01,135.77,600),
    ('Nagoya','Japan',35.18,136.91,1200),
    ('Hamamatsu','Japan',34.71,137.73,350),
    ('Shizuoka','Japan',34.98,138.38,380),
    ('Nagano','Japan',36.65,138.19,300),
    ('Niigata','Japan',37.91,139.04,400),
    ('Utsunomiya','Japan',36.55,139.88,380),
    ('Mito','Japan',36.38,140.47,300),
    ('Sendai','Japan',38.27,140.87,750),   # ~134 km from Tohoku epicenter
    ('Yamagata','Japan',38.24,140.36,320), # ~170 km
    ('Fukushima','Japan',37.75,140.47,350),# ~200 km
    ('Koriyama','Japan',37.40,140.38,280), # ~240 km
    ('Morioka','Japan',39.70,141.15,300),  # ~160 km (north of epicenter)
    ('Hachinohe','Japan',40.51,141.49,250),
    ('Aomori','Japan',40.82,140.75,300),
    ('Akita','Japan',39.71,140.10,280),
    ('Sapporo','Japan',43.06,141.35,800),
    ('Asahikawa','Japan',43.77,142.37,200),
    ('Kushiro','Japan',42.97,144.38,180),
    ('Fukuoka','Japan',33.59,130.40,900),
    ('Kumamoto','Japan',32.80,130.74,400),
    ('Kagoshima','Japan',31.60,130.55,300),
    ('Hiroshima','Japan',34.40,132.46,650),
    ('Matsuyama','Japan',33.84,132.77,280),
    ('Takamatsu','Japan',34.34,134.04,260),
    ('Okayama','Japan',34.66,133.94,320),
    ('Naha','Japan',26.21,127.68,250),
    ('Miyazaki','Japan',31.91,131.42,200),

    # ── South Korea ───────────────────────────────────────────────────────
    ('Seoul','South Korea',37.57,126.98,1800),
    ('Busan','South Korea',35.10,129.04,900),
    ('Incheon','South Korea',37.46,126.71,700),
    ('Daegu','South Korea',35.87,128.60,550),
    ('Daejeon','South Korea',36.35,127.38,400),
    ('Gwangju','South Korea',35.16,126.85,380),
    ('Ulsan','South Korea',35.54,129.31,320),
    ('Suwon','South Korea',37.26,127.00,350),
    ('Pohang','South Korea',36.02,129.37,220),

    # ── China (20 cities) ─────────────────────────────────────────────────
    ('Shanghai','China',31.23,121.47,3100),
    ('Beijing','China',39.91,116.39,2500),
    ('Guangzhou','China',23.13,113.26,1800),
    ('Shenzhen','China',22.54,114.06,1600),
    ('Chengdu','China',30.66,104.06,1200),
    ('Wuhan','China',30.59,114.30,1100),
    ('Tianjin','China',39.14,117.18,900),
    ('Xian','China',34.27,108.95,750),
    ('Chongqing','China',29.56,106.55,950),
    ('Hangzhou','China',30.25,120.16,800),
    ('Nanjing','China',32.06,118.77,700),
    ('Kunming','China',25.05,102.70,450),
    ('Urumqi','China',43.83,87.61,250),
    ('Harbin','China',45.75,126.65,500),
    ('Shenyang','China',41.79,123.43,550),
    ('Qingdao','China',36.07,120.38,600),
    ('Fuzhou','China',26.07,119.30,480),
    ('Xiamen','China',24.48,118.08,420),
    ('Nanchang','China',28.68,115.88,380),
    ('Lanzhou','China',36.06,103.83,280),

    # ── Taiwan ────────────────────────────────────────────────────────────
    ('Taipei','Taiwan',25.04,121.56,950),
    ('Kaohsiung','Taiwan',22.63,120.28,600),
    ('Taichung','Taiwan',24.15,120.67,500),
    ('Tainan','Taiwan',22.99,120.20,380),
    ('Hualien','Taiwan',23.99,121.60,180),

    # ── Indonesia (18 cities — Sumatra, Java, Sulawesi, Maluku) ──────────
    ('Jakarta','Indonesia',-6.21,106.85,1600),
    ('Surabaya','Indonesia',-7.25,112.75,700),
    ('Bandung','Indonesia',-6.91,107.60,550),
    ('Medan','Indonesia',3.59,98.67,400),
    ('Makassar','Indonesia',-5.13,119.41,300),
    ('Palembang','Indonesia',-2.99,104.76,280),
    ('Semarang','Indonesia',-6.97,110.42,350),
    ('Yogyakarta','Indonesia',-7.80,110.36,300),
    ('Pekanbaru','Indonesia',0.51,101.44,220),
    ('Padang','Indonesia',-0.95,100.36,280),  # Sumatra west coast
    ('Banda Aceh','Indonesia',5.55,95.32,200),# Tip of Sumatra — 2004 tsunami
    ('Manado','Indonesia',1.49,124.84,200),   # Sulawesi north
    ('Palu','Indonesia',-0.90,119.87,180),    # Sulawesi 2018 earthquake
    ('Ambon','Indonesia',-3.69,128.18,150),
    ('Mataram','Indonesia',-8.58,116.12,200), # Lombok 2018 earthquake
    ('Jayapura','Indonesia',-2.53,140.72,120),
    ('Balikpapan','Indonesia',-1.27,116.83,220),
    ('Kupang','Indonesia',-10.17,123.61,150),

    # ── Philippines (12 cities) ──────────────────────────────────────────
    ('Manila','Philippines',14.60,120.98,900),
    ('Quezon City','Philippines',14.68,121.03,500),
    ('Cebu','Philippines',10.32,123.90,400),
    ('Davao','Philippines',7.07,125.61,300),
    ('Zamboanga','Philippines',6.91,122.07,200),
    ('Cagayan de Oro','Philippines',8.48,124.65,220),
    ('General Santos','Philippines',6.11,125.17,180),
    ('Tacloban','Philippines',11.24,125.00,200), # Haiyan 2013
    ('Legazpi','Philippines',13.14,123.73,180),
    ('Iloilo','Philippines',10.72,122.56,200),
    ('Bacolod','Philippines',10.68,122.95,200),
    ('Baguio','Philippines',16.41,120.59,180),

    # ── Thailand, Vietnam, Malaysia, Myanmar ─────────────────────────────
    ('Bangkok','Thailand',13.75,100.52,950),
    ('Chiang Mai','Thailand',18.79,98.98,300),
    ('Phuket','Thailand',7.89,98.40,250),
    ('Ho Chi Minh City','Vietnam',10.82,106.63,700),
    ('Hanoi','Vietnam',21.03,105.84,550),
    ('Da Nang','Vietnam',16.07,108.22,250),
    ('Kuala Lumpur','Malaysia',3.14,101.69,750),
    ('Penang','Malaysia',5.41,100.33,300),
    ('Singapore','Singapore',1.35,103.82,900),
    ('Yangon','Myanmar',16.87,96.19,300),
    ('Mandalay','Myanmar',21.97,96.08,200),
    ('Phnom Penh','Cambodia',11.56,104.92,200),
    ('Vientiane','Laos',17.97,102.60,120),

    # ── South Asia ───────────────────────────────────────────────────────
    ('Mumbai','India',19.08,72.88,2200),
    ('Delhi','India',28.70,77.10,2000),
    ('Bangalore','India',12.97,77.59,1200),
    ('Chennai','India',13.08,80.27,900),
    ('Kolkata','India',22.57,88.36,800),
    ('Hyderabad','India',17.38,78.49,750),
    ('Pune','India',18.52,73.86,600),
    ('Ahmedabad','India',23.03,72.58,550),
    ('Jaipur','India',26.91,75.79,400),
    ('Surat','India',21.17,72.83,380),
    ('Lucknow','India',26.85,80.95,350),
    ('Kanpur','India',26.46,80.33,300),
    ('Nagpur','India',21.15,79.08,280),
    ('Visakhapatnam','India',17.68,83.22,320),
    ('Bhubaneswar','India',20.30,85.82,250),
    ('Dhaka','Bangladesh',23.81,90.41,600),
    ('Chittagong','Bangladesh',22.33,91.84,280),
    ('Karachi','Pakistan',24.86,67.01,700),
    ('Lahore','Pakistan',31.55,74.35,600),
    ('Islamabad','Pakistan',33.72,73.04,300),
    ('Peshawar','Pakistan',34.01,71.56,250),  # near Kashmir fault zone
    ('Quetta','Pakistan',30.19,67.00,200),
    ('Colombo','Sri Lanka',6.93,79.86,400),
    ('Kathmandu','Nepal',27.71,85.31,250),
    ('Pokhara','Nepal',28.21,83.99,150),

    # ── Middle East / Central Asia ────────────────────────────────────────
    ('Tehran','Iran',35.69,51.39,800),
    ('Mashhad','Iran',36.30,59.61,450),
    ('Isfahan','Iran',32.66,51.68,350),
    ('Tabriz','Iran',38.08,46.29,380),        # near North Tabriz fault
    ('Shiraz','Iran',29.61,52.53,280),
    ('Istanbul','Turkey',41.01,28.95,1200),
    ('Ankara','Turkey',39.93,32.86,600),
    ('Izmir','Turkey',38.42,27.14,450),
    ('Bursa','Turkey',40.18,29.06,350),
    ('Adana','Turkey',37.00,35.32,300),
    ('Gaziantep','Turkey',37.07,37.38,280),
    ('Konya','Turkey',37.87,32.48,260),
    ('Kayseri','Turkey',38.73,35.49,220),
    ('Erzurum','Turkey',39.91,41.27,200),     # near North Anatolian fault
    ('Beirut','Lebanon',33.89,35.50,300),
    ('Amman','Jordan',31.95,35.93,280),
    ('Baghdad','Iraq',33.34,44.40,400),
    ('Riyadh','Saudi Arabia',24.69,46.72,600),
    ('Dubai','UAE',25.20,55.27,700),
    ('Abu Dhabi','UAE',24.45,54.38,450),
    ('Kuwait City','Kuwait',29.37,47.98,250),
    ('Muscat','Oman',23.61,58.59,200),
    ('Doha','Qatar',25.29,51.53,300),
    ('Kabul','Afghanistan',34.52,69.18,200),
    ('Almaty','Kazakhstan',43.25,76.95,350),
    ('Tashkent','Uzbekistan',41.30,69.24,300),
    ('Baku','Azerbaijan',40.41,49.87,350),
    ('Tbilisi','Georgia',41.69,44.83,280),
    ('Yerevan','Armenia',40.18,44.51,220),

    # ── Europe ────────────────────────────────────────────────────────────
    ('London','UK',51.51,-0.13,3500),
    ('Birmingham','UK',52.48,-1.90,900),
    ('Manchester','UK',53.48,-2.24,850),
    ('Glasgow','UK',55.86,-4.26,600),
    ('Paris','France',48.86,2.35,3200),
    ('Lyon','France',45.75,4.85,800),
    ('Marseille','France',43.30,5.37,700),
    ('Toulouse','France',43.60,1.44,600),
    ('Berlin','Germany',52.52,13.41,2000),
    ('Hamburg','Germany',53.55,9.99,1100),
    ('Munich','Germany',48.14,11.58,1200),
    ('Frankfurt','Germany',50.11,8.68,950),
    ('Cologne','Germany',50.94,6.96,800),
    ('Stuttgart','Germany',48.78,9.18,700),
    ('Madrid','Spain',40.42,-3.70,1800),
    ('Barcelona','Spain',41.39,2.15,1200),
    ('Valencia','Spain',39.47,-0.38,600),
    ('Seville','Spain',37.39,-5.99,500),
    ('Malaga','Spain',36.72,-4.42,350),
    ('Lisbon','Portugal',38.72,-9.14,700),
    ('Porto','Portugal',41.16,-8.63,400),
    ('Rome','Italy',41.90,12.50,1600),
    ('Milan','Italy',45.46,9.19,1400),
    ('Naples','Italy',40.85,14.27,700),
    ('Turin','Italy',45.07,7.69,600),
    ('Palermo','Italy',38.12,13.36,350),       # Sicily seismic zone
    ('Catania','Italy',37.50,15.09,300),        # Etna area
    ('Athens','Greece',37.98,23.73,800),
    ('Thessaloniki','Greece',40.64,22.94,350),
    ('Patras','Greece',38.25,21.73,220),
    ('Amsterdam','Netherlands',52.37,4.90,1100),
    ('Rotterdam','Netherlands',51.92,4.48,700),
    ('Brussels','Belgium',50.85,4.35,900),
    ('Antwerp','Belgium',51.22,4.40,500),
    ('Vienna','Austria',48.21,16.37,900),
    ('Zurich','Switzerland',47.37,8.55,800),
    ('Geneva','Switzerland',46.20,6.14,500),
    ('Prague','Czech Republic',50.08,14.44,700),
    ('Warsaw','Poland',52.23,21.01,900),
    ('Krakow','Poland',50.06,19.94,400),
    ('Budapest','Hungary',47.50,19.04,600),
    ('Bucharest','Romania',44.43,26.10,500),
    ('Sofia','Bulgaria',42.70,23.32,350),
    ('Belgrade','Serbia',44.80,20.46,400),
    ('Zagreb','Croatia',45.81,15.98,300),
    ('Ljubljana','Slovenia',46.05,14.51,200),
    ('Kyiv','Ukraine',50.45,30.52,700),
    ('Kharkiv','Ukraine',49.99,36.23,350),
    ('Minsk','Belarus',53.90,27.57,400),
    ('Riga','Latvia',56.95,24.11,250),
    ('Vilnius','Lithuania',54.69,25.28,220),
    ('Tallinn','Estonia',59.44,24.75,180),
    ('Helsinki','Finland',60.17,24.94,600),
    ('Stockholm','Sweden',59.33,18.07,800),
    ('Oslo','Norway',59.91,10.75,700),
    ('Copenhagen','Denmark',55.68,12.57,700),
    ('Reykjavik','Iceland',64.14,-21.94,150),

    # ── Russia ────────────────────────────────────────────────────────────
    ('Moscow','Russia',55.75,37.62,1800),
    ('Saint Petersburg','Russia',59.94,30.32,1000),
    ('Novosibirsk','Russia',55.02,82.93,400),
    ('Vladivostok','Russia',43.12,131.89,250),
    ('Petropavlovsk-Kamchatsky','Russia',53.02,158.65,150), # Kamchatka, very active
    ('Yuzhno-Sakhalinsk','Russia',46.96,142.74,180),        # Sakhalin seismic
    ('Khabarovsk','Russia',48.48,135.08,200),

    # ── Africa ────────────────────────────────────────────────────────────
    ('Cairo','Egypt',30.04,31.24,700),
    ('Alexandria','Egypt',31.20,29.92,400),
    ('Lagos','Nigeria',6.45,3.39,500),
    ('Abuja','Nigeria',9.07,7.40,250),
    ('Nairobi','Kenya',-1.29,36.82,400),
    ('Mombasa','Kenya',-4.05,39.67,180),
    ('Addis Ababa','Ethiopia',9.03,38.74,300),
    ('Dar es Salaam','Tanzania',-6.79,39.21,220),
    ('Johannesburg','South Africa',-26.20,28.04,800),
    ('Cape Town','South Africa',-33.92,18.42,700),
    ('Durban','South Africa',-29.86,31.02,450),
    ('Casablanca','Morocco',33.59,-7.62,450),
    ('Algiers','Algeria',36.74,3.06,400),
    ('Tunis','Tunisia',36.82,10.17,300),
    ('Tripoli','Libya',32.90,13.18,200),
    ('Khartoum','Sudan',15.55,32.53,200),
    ('Accra','Ghana',5.56,-0.20,280),
    ('Dakar','Senegal',14.72,-17.47,200),
    ('Kinshasa','DR Congo',-4.33,15.32,250),
    ('Luanda','Angola',-8.84,13.23,200),
    ('Kampala','Uganda',0.32,32.58,180),
    ('Lusaka','Zambia',-15.41,28.28,160),
    ('Harare','Zimbabwe',-17.83,31.05,180),
    ('Antananarivo','Madagascar',-18.91,47.54,150),

    # ── USA (32 cities — Pacific seismic coverage) ────────────────────────
    ('New York','USA',40.71,-74.01,4000),
    ('Los Angeles','USA',34.05,-118.24,2800),
    ('Chicago','USA',41.85,-87.65,2200),
    ('Houston','USA',29.76,-95.37,1600),
    ('Phoenix','USA',33.45,-112.07,1100),
    ('Philadelphia','USA',39.95,-75.17,1200),
    ('San Antonio','USA',29.42,-98.49,800),
    ('San Diego','USA',32.72,-117.15,900),
    ('Dallas','USA',32.78,-96.80,1100),
    ('San Jose','USA',37.34,-121.89,800),
    ('San Francisco','USA',37.77,-122.42,1900),
    ('Seattle','USA',47.61,-122.33,1400),
    ('Tacoma','USA',47.25,-122.44,500),      # Cascadia subduction zone
    ('Olympia','USA',47.04,-122.90,300),
    ('Portland','USA',45.52,-122.68,750),
    ('Eugene','USA',44.05,-123.09,300),
    ('Denver','USA',39.74,-104.98,900),
    ('Boston','USA',42.36,-71.06,1200),
    ('Nashville','USA',36.17,-86.78,700),
    ('Las Vegas','USA',36.17,-115.14,700),
    ('Miami','USA',25.77,-80.19,1500),
    ('Atlanta','USA',33.75,-84.39,1000),
    ('Minneapolis','USA',44.98,-93.27,700),
    ('Honolulu','USA',21.31,-157.86,500),
    ('Anchorage','USA',61.22,-149.90,300),   # Alaska — very active
    ('Fairbanks','USA',64.84,-147.72,180),
    ('New Orleans','USA',29.95,-90.07,600),
    ('Tampa','USA',27.95,-82.46,700),
    ('Sacramento','USA',38.58,-121.49,600),
    ('Kansas City','USA',39.10,-94.58,550),
    ('Columbus','USA',39.96,-82.99,600),
    ('Charlotte','USA',35.23,-80.84,650),

    # ── Canada ────────────────────────────────────────────────────────────
    ('Toronto','Canada',43.70,-79.42,1800),
    ('Montreal','Canada',45.50,-73.57,1200),
    ('Vancouver','Canada',49.25,-123.12,1000),
    ('Victoria','Canada',48.43,-123.37,350),  # Cascadia subduction zone
    ('Calgary','Canada',51.05,-114.07,600),
    ('Ottawa','Canada',45.42,-75.69,500),
    ('Edmonton','Canada',53.54,-113.49,500),
    ('Quebec City','Canada',46.81,-71.21,300),
    ('Winnipeg','Canada',49.90,-97.14,350),

    # ── Mexico & Central America ──────────────────────────────────────────
    ('Mexico City','Mexico',19.43,-99.13,1700),
    ('Guadalajara','Mexico',20.66,-103.35,700),
    ('Monterrey','Mexico',25.67,-100.31,600),
    ('Puebla','Mexico',19.04,-98.20,400),
    ('Tijuana','Mexico',32.52,-117.04,300),
    ('Acapulco','Mexico',16.86,-99.88,300),    # Pacific coast, seismically active
    ('Oaxaca','Mexico',17.07,-96.72,250),
    ('Colima','Mexico',19.24,-103.72,200),     # near Colima volcano/fault
    ('Veracruz','Mexico',19.18,-96.14,300),
    ('Merida','Mexico',20.97,-89.62,250),
    ('Guatemala City','Guatemala',14.64,-90.51,300),
    ('San Salvador','El Salvador',13.69,-89.19,220),
    ('Tegucigalpa','Honduras',14.09,-87.21,180),
    ('Managua','Nicaragua',12.13,-86.28,160),
    ('San Jose','Costa Rica',9.93,-84.08,250),
    ('Panama City','Panama',8.99,-79.52,280),

    # ── South America (Ring of Fire emphasis) ────────────────────────────
    ('Bogota','Colombia',4.71,-74.07,800),
    ('Medellin','Colombia',6.25,-75.56,500),
    ('Cali','Colombia',3.44,-76.52,380),
    ('Quito','Ecuador',-0.22,-78.51,350),
    ('Guayaquil','Ecuador',-2.17,-79.92,300),
    ('Lima','Peru',-12.05,-77.04,750),
    ('Arequipa','Peru',-16.41,-71.54,280),   # near Peru subduction zone
    ('Cusco','Peru',-13.53,-71.97,180),
    ('La Paz','Bolivia',-16.50,-68.15,280),
    ('Asuncion','Paraguay',-25.29,-57.65,200),
    ('Santiago','Chile',-33.46,-70.65,900),
    ('Valparaiso','Chile',-33.04,-71.63,350),
    ('Concepcion','Chile',-36.82,-73.04,300),
    ('Antofagasta','Chile',-23.65,-70.40,280),  # northern Chile
    ('Iquique','Chile',-20.21,-70.14,250),
    ('Temuco','Chile',-38.74,-72.59,220),
    ('Puerto Montt','Chile',-41.47,-72.94,200),
    ('Buenos Aires','Argentina',-34.61,-58.38,1100),
    ('Cordoba','Argentina',-31.42,-64.18,450),
    ('Rosario','Argentina',-32.95,-60.65,380),
    ('Mendoza','Argentina',-32.89,-68.83,300),  # near Andes fault zone
    ('Montevideo','Uruguay',-34.90,-56.19,350),
    ('Sao Paulo','Brazil',-23.55,-46.63,1800),
    ('Rio de Janeiro','Brazil',-22.91,-43.17,1400),
    ('Brasilia','Brazil',-15.78,-47.93,700),
    ('Salvador','Brazil',-12.97,-38.50,500),
    ('Fortaleza','Brazil',-3.72,-38.54,450),
    ('Manaus','Brazil',-3.10,-60.02,280),
    ('Recife','Brazil',-8.06,-34.87,400),
    ('Porto Alegre','Brazil',-30.03,-51.23,500),
    ('Caracas','Venezuela',10.50,-66.93,450),
    ('Maracaibo','Venezuela',10.66,-71.62,280),
    ('Georgetown','Guyana',6.80,-58.16,120),
    ('Paramaribo','Suriname',5.87,-55.17,100),

    # ── Oceania / Pacific ─────────────────────────────────────────────────
    ('Sydney','Australia',-33.87,151.21,1800),
    ('Melbourne','Australia',-37.81,144.96,1600),
    ('Brisbane','Australia',-27.47,153.02,1000),
    ('Perth','Australia',-31.95,115.86,900),
    ('Adelaide','Australia',-34.93,138.60,700),
    ('Canberra','Australia',-35.28,149.13,400),
    ('Darwin','Australia',-12.46,130.84,200),
    ('Hobart','Australia',-42.88,147.33,200),
    ('Auckland','New Zealand',-36.85,174.76,600),
    ('Wellington','New Zealand',-41.29,174.78,350),
    ('Christchurch','New Zealand',-43.53,172.64,300),
    ('Hamilton','New Zealand',-37.79,175.28,200),
    ('Napier','New Zealand',-39.49,176.92,180),  # Hawke's Bay seismic
    ('Dunedin','New Zealand',-45.88,170.50,180),
    ('Port Moresby','Papua New Guinea',-9.44,147.18,150),
    ('Lae','Papua New Guinea',-6.73,146.99,120),
    ('Suva','Fiji',-18.14,178.44,120),
    ('Honiara','Solomon Islands',-9.43,160.05,80),
    ('Port Vila','Vanuatu',-17.73,168.32,70),
    ('Nuku alofa','Tonga',-21.14,-175.22,60),
    ('Apia','Samoa',-13.83,-171.77,60),
    ('Papeete','French Polynesia',-17.54,-149.57,80),
    ('Noumea','New Caledonia',-22.27,166.46,90),

    # ── Additional seismic/coastal cities for better exposure coverage ────
    # Japan — more coastal cities near subduction zone
    ('Ishinomaki','Japan',38.43,141.30,350),    # directly hit by 2011 tsunami
    ('Kamaishi','Japan',39.28,141.88,200),      # Tohoku coast
    ('Ofunato','Japan',39.07,141.71,180),       # Tohoku coast
    ('Kesennuma','Japan',38.91,141.57,220),     # Tohoku coast
    ('Iwaki','Japan',37.05,140.89,400),         # Fukushima coast
    ('Hitachi','Japan',36.60,140.65,280),       # Ibaraki coast
    ('Tokushima','Japan',34.07,134.55,250),
    ('Wakayama','Japan',34.23,135.17,300),      # Nankai trough
    ('Tsu','Japan',34.72,136.51,250),           # Nankai trough
    ('Numazu','Japan',35.10,138.86,280),        # Suruga trough

    # Chile — long seismic coast
    ('Arica','Chile',-18.48,-70.33,200),
    ('Copiapo','Chile',-27.37,-70.33,180),
    ('La Serena','Chile',-29.91,-71.25,250),
    ('Talca','Chile',-35.43,-71.65,220),
    ('Valdivia','Chile',-39.81,-73.25,280),     # 1960 M9.5 epicenter region
    ('Chillan','Chile',-36.62,-72.10,200),
    ('Osorno','Chile',-40.57,-73.14,180),
    ('Coquimbo','Chile',-29.95,-71.34,220),     # 2015 M8.3 nearby

    # Peru — subduction zone
    ('Ica','Peru',-14.07,-75.73,200),           # 2007 M8.0 epicenter
    ('Nazca','Peru',-14.83,-75.00,150),
    ('Tacna','Peru',-18.01,-70.25,180),
    ('Moquegua','Peru',-17.20,-70.94,160),
    ('Trujillo','Peru',-8.11,-79.03,300),
    ('Chiclayo','Peru',-6.77,-79.84,250),
    ('Piura','Peru',-5.19,-80.63,220),
    ('Callao','Peru',-12.06,-77.12,400),        # port next to Lima

    # Indonesia — more coastal/island cities
    ('Bengkulu','Indonesia',-3.80,102.26,200),  # Sumatra west coast
    ('Sibolga','Indonesia',1.74,98.78,150),     # Sumatra west coast
    ('Ternate','Indonesia',0.79,127.38,130),    # Maluku
    ('Gorontalo','Indonesia',0.54,123.06,160),
    ('Kendari','Indonesia',-3.97,122.51,180),   # Sulawesi
    ('Sorong','Indonesia',-0.88,131.25,140),    # Papua

    # Mexico — Pacific coast
    ('Lazaro Cardenas','Mexico',17.96,-102.20,200),
    ('Manzanillo','Mexico',19.11,-104.34,220),
    ('Zihuatanejo','Mexico',17.64,-101.55,180),
    ('Puerto Vallarta','Mexico',20.65,-105.23,300),
    ('Salina Cruz','Mexico',16.17,-95.20,180),
    ('Tapachula','Mexico',14.90,-92.27,200),

    # Central America — more coverage
    ('Quetzaltenango','Guatemala',14.83,-91.52,180),
    ('San Miguel','El Salvador',13.47,-88.18,160),
    ('Leon','Nicaragua',12.44,-86.88,150),
    ('David','Panama',8.43,-82.43,180),

    # Caribbean — seismic zone
    ('Port-au-Prince','Haiti',18.54,-72.34,200),# 2010 M7.0
    ('Santo Domingo','Dominican Republic',18.47,-69.94,350),
    ('San Juan','Puerto Rico',18.47,-66.10,400),
    ('Kingston','Jamaica',18.00,-76.80,250),
    ('Bridgetown','Barbados',13.10,-59.62,120),
    ('Fort-de-France','Martinique',14.62,-61.06,150),

    # Mediterranean — seismic
    ('Antalya','Turkey',36.90,30.70,350),
    ('Van','Turkey',38.50,43.38,200),           # 2011 M7.1
    ('Elazig','Turkey',38.67,39.22,200),        # 2020 M6.7
    ('Hatay','Turkey',36.20,36.16,250),         # 2023 M7.8 region
    ('Kahramanmaras','Turkey',37.58,36.93,200), # 2023 M7.8 epicenter
    ('Heraklion','Greece',35.34,25.13,250),     # Crete
    ('Rhodes','Greece',36.43,28.22,180),
    ('Messina','Italy',38.19,15.55,200),        # Strait of Messina seismic
    ('LAquila','Italy',42.35,13.40,180),        # 2009 M6.3

    # South Asia — more coverage
    ('Guwahati','India',26.14,91.74,280),       # NE India seismic
    ('Shillong','India',25.57,91.88,180),       # seismic zone V
    ('Imphal','India',24.82,93.95,150),
    ('Patna','India',25.61,85.14,350),
    ('Muzaffarabad','Pakistan',34.37,73.47,180),# 2005 M7.6 epicenter
    ('Rawalpindi','Pakistan',33.60,73.05,350),
    ('Sylhet','Bangladesh',24.90,91.87,200),
    ('Cox Bazar','Bangladesh',21.45,92.01,150),

    # East Africa rift
    ('Goma','DR Congo',-1.68,29.23,120),
    ('Bujumbura','Burundi',-3.38,29.36,130),
    ('Kigali','Rwanda',-1.94,30.06,180),
    ('Djibouti','Djibouti',11.59,43.15,120),

    # Pacific Islands — more coverage
    ('Rabaul','Papua New Guinea',-4.20,152.17,100),
    ('Wewak','Papua New Guinea',-3.90,143.86,90),
    ('Labasa','Fiji',-16.43,179.36,80),
    ('Luganville','Vanuatu',-15.52,167.17,70),
    ('Gizo','Solomon Islands',-8.10,156.84,60),

    # Alaska/Pacific — more coverage
    ('Kodiak','USA',57.79,-152.41,150),
    ('Juneau','USA',58.30,-134.42,200),
    ('Sitka','USA',57.05,-135.33,120),
    ('Unalaska','USA',53.87,-166.53,80),
    ('Palmer','USA',61.60,-149.11,180),

    # Cascadia — boost
    ('Bellingham','USA',48.76,-122.49,300),
    ('Astoria','USA',46.19,-123.83,180),
    ('Crescent City','USA',41.76,-124.20,150),
    ('Eureka','USA',40.80,-124.16,200),
    ('Coos Bay','USA',43.37,-124.22,160),
    ('Nanaimo','Canada',49.17,-123.94,250),
    ('Kelowna','Canada',49.89,-119.50,200),
    ('Prince Rupert','Canada',54.32,-130.32,120),

    # California — boost
    ('Santa Barbara','USA',34.42,-119.70,500),
    ('Ventura','USA',34.27,-119.23,400),
    ('Riverside','USA',33.95,-117.40,600),
    ('Bakersfield','USA',35.37,-119.02,350),
    ('Fresno','USA',36.75,-119.77,400),
    ('Oakland','USA',37.80,-122.27,800),
    ('Santa Cruz','USA',36.97,-122.03,300),
    ('Monterey','USA',36.60,-121.89,250),
    ('San Bernardino','USA',34.11,-117.29,450),
    ('Palm Springs','USA',33.83,-116.55,300),
    ('Long Beach','USA',33.77,-118.19,700),
    ('Irvine','USA',33.68,-117.83,550),
    ('Pasadena','USA',34.15,-118.14,450),

    # New Zealand — more coverage
    ('Gisborne','New Zealand',-38.66,178.02,150),
    ('New Plymouth','New Zealand',-39.07,174.08,160),
    ('Tauranga','New Zealand',-37.69,176.17,220),
    ('Palmerston North','New Zealand',-40.36,175.61,180),
    ('Nelson','New Zealand',-41.27,173.28,160),

    # Taiwan — boost
    ('Hsinchu','Taiwan',24.80,120.97,350),
    ('Keelung','Taiwan',25.13,121.74,200),
    ('Chiayi','Taiwan',23.48,120.45,220),
    ('Pingtung','Taiwan',22.67,120.49,250),
    ('Yilan','Taiwan',24.76,121.75,180),

    # Iran — more seismic cities
    ('Bam','Iran',29.11,58.36,180),             # 2003 M6.6
    ('Kerman','Iran',30.28,57.08,300),
    ('Zahedan','Iran',29.50,60.86,200),
    ('Rasht','Iran',37.28,49.59,350),           # near Caspian seismic zone
    ('Bandar Abbas','Iran',27.18,56.27,280),
    ('Ahvaz','Iran',31.32,48.68,400),
    ('Sanandaj','Iran',35.31,46.99,200),
]

df = pd.DataFrame(cities, columns=['city', 'country', 'lat', 'lon', 'policy_count'])
df.to_csv('data/policyholders.csv', index=False)
print(f'Generated {len(df)} rows, total policies: {df["policy_count"].sum():,}')
print(df.groupby('country')['policy_count'].agg(['count', 'sum']).sort_values('sum', ascending=False).head(15))
