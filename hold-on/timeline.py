"""映像と音の共通の時間割。1小節=3秒(8分の6拍子、8分音符=0.5秒=12コマ)、24コマ/秒"""
BAR=3.0; FPS=24; NBAR=84
def t(bar,e=0.): return (bar-1)*BAR+e*.5
SHOT=[ # 名前, 始まりの小節, 終わりの小節(その頭まで)
 ('closed',1,6),('grip',6,14),
 ('m1',14,15),('m2',15,16),('m3',16,16.5),('m4',16.5,17),('m5',17,17.25),('m6',17.25,17.5),('m7',17.5,17.75),('m8',17.75,20),
 ('names',20,23),('mud',23,26),('print',26,28),('rest',28,32),('fire',32,36),('ash',36,40),('dark',40,42),
 ('canopy',42,45),('climb',45,48),('fur',48,52),
 ('stand',52,55),('reach',55,59),('held',59,61),
 ('line1',61,63),('line2',63,65),('line3',65,67),('line4',67,69),('line5',69,72),('earth',72,75),
 ('home',75,80),('end',80,85)]
TEXT=[ # 始まり(秒), 終わり(秒), 文, 小さな年の表示
 (7.2,12.2,'You were born|with your hands closed.',''),
 (22.6,27.0,'Touch a newborn’s palm,|and it holds on.',''),
 (28.2,31.6,'No one teaches it.',''),
 (33.2,38.2,'So who is it|holding on to?',''),
 (39.3,41.7,'Your mother.',''),(42.3,44.7,'Her mother.','1940'),(45.05,46.45,'Hers.','1923'),(46.55,47.95,'Hers.','1906'),
 (51.0,56.4,'8 mothers ago, the photographs stop.','200 years'),
 (59.0,65.2,'200 mothers ago, the names stop.','5,000 years'),
 (67.2,72.4,'400 mothers ago, someone carried a child','10,000 years'),(72.4,75.0,'across a mile of mud.','10,000 years'),
 (76.6,80.4,'The footprints are still there.','10,000 years'),
 (82.6,87.6,'3,000 mothers ago, a child was laid to rest','78,000 years'),(87.6,92.2,'with a pillow under its head.','78,000 years'),
 (96.0,102.4,'40,000 mothers ago, the fires go out.','1,000,000 years'),
 (106.4,112.0,'146,000 mothers ago, a small one and a tall one','3,660,000 years'),(112.0,116.4,'walked through the ash, side by side.','3,660,000 years'),
 (118.2,122.4,'280,000 mothers ago','7,000,000 years'),
 (133.0,136.6,'She needed both hands to climb.',''),(137.2,140.8,'So her child did the holding.',''),
 (146.0,151.6,'This is what your hand remembers.',''),
 (153.4,155.6,'We came down.',''),(156.2,158.4,'We stood up.',''),(159.0,161.6,'We lost our fur.',''),
 (163.2,167.4,'And a child reached for its mother,',''),(168.2,172.4,'and there was nothing to hold.',''),
 (174.6,178.0,'So she held the child.',''),(178.6,181.8,'That was the beginning of us.',''),
 (187.2,191.4,'Not always by the one who bore them.',''),(192.6,196.8,'But always, by someone.',''),
 (204.6,209.6,'280,000 times, someone held on.',''),(213.2,218.6,'No one let go.',''),
 (234.4,239.4,'Hold on.',''),(243.4,248.6,'for whoever held you','')]
