% ============================================================
% instance_ta01.lp -- TA01 benchmark (Taillard 1993)
% Source: job-shop-lib v1.7.0 (bundled benchmark data), cross-verified
% against JSPLIB metadata and multiple published results tables.
% Known optimal makespan: 1231.
% ============================================================

job(j1). job(j2). job(j3). job(j4). job(j5). job(j6). job(j7). job(j8). job(j9). job(j10). job(j11). job(j12). job(j13). job(j14). job(j15).
machine(m1). machine(m2). machine(m3). machine(m4). machine(m5). machine(m6). machine(m7). machine(m8). machine(m9). machine(m10). machine(m11). machine(m12). machine(m13). machine(m14). machine(m15).

operation(j1o1,j1,m7,94).
operation(j1o2,j1,m13,66).
operation(j1o3,j1,m5,10).
operation(j1o4,j1,m8,53).
operation(j1o5,j1,m4,26).
operation(j1o6,j1,m3,15).
operation(j1o7,j1,m11,65).
operation(j1o8,j1,m12,82).
operation(j1o9,j1,m9,10).
operation(j1o10,j1,m15,27).
operation(j1o11,j1,m10,93).
operation(j1o12,j1,m14,92).
operation(j1o13,j1,m6,96).
operation(j1o14,j1,m1,70).
operation(j1o15,j1,m2,83).

operation(j2o1,j2,m5,74).
operation(j2o2,j2,m6,31).
operation(j2o3,j2,m8,88).
operation(j2o4,j2,m15,51).
operation(j2o5,j2,m14,57).
operation(j2o6,j2,m9,78).
operation(j2o7,j2,m12,8).
operation(j2o8,j2,m10,7).
operation(j2o9,j2,m7,91).
operation(j2o10,j2,m11,79).
operation(j2o11,j2,m1,18).
operation(j2o12,j2,m4,51).
operation(j2o13,j2,m13,18).
operation(j2o14,j2,m2,99).
operation(j2o15,j2,m3,33).

operation(j3o1,j3,m2,4).
operation(j3o2,j3,m9,82).
operation(j3o3,j3,m10,40).
operation(j3o4,j3,m13,86).
operation(j3o5,j3,m7,50).
operation(j3o6,j3,m12,54).
operation(j3o7,j3,m14,21).
operation(j3o8,j3,m6,6).
operation(j3o9,j3,m1,54).
operation(j3o10,j3,m3,68).
operation(j3o11,j3,m8,82).
operation(j3o12,j3,m11,20).
operation(j3o13,j3,m5,39).
operation(j3o14,j3,m4,35).
operation(j3o15,j3,m15,68).

operation(j4o1,j4,m6,73).
operation(j4o2,j4,m3,23).
operation(j4o3,j4,m10,30).
operation(j4o4,j4,m7,30).
operation(j4o5,j4,m11,53).
operation(j4o6,j4,m1,94).
operation(j4o7,j4,m14,58).
operation(j4o8,j4,m5,93).
operation(j4o9,j4,m8,32).
operation(j4o10,j4,m15,91).
operation(j4o11,j4,m12,30).
operation(j4o12,j4,m9,56).
operation(j4o13,j4,m13,27).
operation(j4o14,j4,m2,92).
operation(j4o15,j4,m4,9).

operation(j5o1,j5,m8,78).
operation(j5o2,j5,m9,23).
operation(j5o3,j5,m7,21).
operation(j5o4,j5,m11,60).
operation(j5o5,j5,m5,36).
operation(j5o6,j5,m10,29).
operation(j5o7,j5,m3,95).
operation(j5o8,j5,m15,99).
operation(j5o9,j5,m13,79).
operation(j5o10,j5,m6,76).
operation(j5o11,j5,m2,93).
operation(j5o12,j5,m14,42).
operation(j5o13,j5,m12,52).
operation(j5o14,j5,m1,42).
operation(j5o15,j5,m4,96).

operation(j6o1,j6,m6,29).
operation(j6o2,j6,m4,61).
operation(j6o3,j6,m13,88).
operation(j6o4,j6,m14,70).
operation(j6o5,j6,m12,16).
operation(j6o6,j6,m5,31).
operation(j6o7,j6,m15,65).
operation(j6o8,j6,m8,83).
operation(j6o9,j6,m3,78).
operation(j6o10,j6,m2,26).
operation(j6o11,j6,m11,50).
operation(j6o12,j6,m1,87).
operation(j6o13,j6,m10,62).
operation(j6o14,j6,m7,14).
operation(j6o15,j6,m9,30).

operation(j7o1,j7,m13,18).
operation(j7o2,j7,m4,75).
operation(j7o3,j7,m8,20).
operation(j7o4,j7,m9,4).
operation(j7o5,j7,m15,91).
operation(j7o6,j7,m7,68).
operation(j7o7,j7,m2,19).
operation(j7o8,j7,m12,54).
operation(j7o9,j7,m5,85).
operation(j7o10,j7,m6,73).
operation(j7o11,j7,m3,43).
operation(j7o12,j7,m11,24).
operation(j7o13,j7,m1,37).
operation(j7o14,j7,m14,87).
operation(j7o15,j7,m10,66).

operation(j8o1,j8,m12,32).
operation(j8o2,j8,m6,52).
operation(j8o3,j8,m1,9).
operation(j8o4,j8,m8,49).
operation(j8o5,j8,m13,61).
operation(j8o6,j8,m14,35).
operation(j8o7,j8,m15,99).
operation(j8o8,j8,m2,62).
operation(j8o9,j8,m3,6).
operation(j8o10,j8,m9,62).
operation(j8o11,j8,m5,7).
operation(j8o12,j8,m4,80).
operation(j8o13,j8,m10,3).
operation(j8o14,j8,m7,57).
operation(j8o15,j8,m11,7).

operation(j9o1,j9,m11,85).
operation(j9o2,j9,m12,30).
operation(j9o3,j9,m7,96).
operation(j9o4,j9,m15,91).
operation(j9o5,j9,m1,13).
operation(j9o6,j9,m2,87).
operation(j9o7,j9,m3,82).
operation(j9o8,j9,m6,83).
operation(j9o9,j9,m13,78).
operation(j9o10,j9,m5,56).
operation(j9o11,j9,m9,85).
operation(j9o12,j9,m8,8).
operation(j9o13,j9,m10,66).
operation(j9o14,j9,m14,88).
operation(j9o15,j9,m4,15).

operation(j10o1,j10,m7,5).
operation(j10o2,j10,m12,59).
operation(j10o3,j10,m10,30).
operation(j10o4,j10,m3,60).
operation(j10o5,j10,m9,41).
operation(j10o6,j10,m1,17).
operation(j10o7,j10,m14,66).
operation(j10o8,j10,m4,89).
operation(j10o9,j10,m11,78).
operation(j10o10,j10,m8,88).
operation(j10o11,j10,m2,69).
operation(j10o12,j10,m13,45).
operation(j10o13,j10,m15,82).
operation(j10o14,j10,m5,6).
operation(j10o15,j10,m6,13).

operation(j11o1,j11,m5,90).
operation(j11o2,j11,m8,27).
operation(j11o3,j11,m14,1).
operation(j11o4,j11,m1,8).
operation(j11o5,j11,m6,91).
operation(j11o6,j11,m13,80).
operation(j11o7,j11,m7,89).
operation(j11o8,j11,m9,49).
operation(j11o9,j11,m15,32).
operation(j11o10,j11,m11,28).
operation(j11o11,j11,m4,90).
operation(j11o12,j11,m2,93).
operation(j11o13,j11,m12,6).
operation(j11o14,j11,m10,35).
operation(j11o15,j11,m3,73).

operation(j12o1,j12,m3,47).
operation(j12o2,j12,m15,43).
operation(j12o3,j12,m1,75).
operation(j12o4,j12,m13,8).
operation(j12o5,j12,m7,51).
operation(j12o6,j12,m11,3).
operation(j12o7,j12,m8,84).
operation(j12o8,j12,m6,34).
operation(j12o9,j12,m9,28).
operation(j12o10,j12,m10,60).
operation(j12o11,j12,m14,69).
operation(j12o12,j12,m2,45).
operation(j12o13,j12,m4,67).
operation(j12o14,j12,m12,58).
operation(j12o15,j12,m5,87).

operation(j13o1,j13,m6,65).
operation(j13o2,j13,m9,62).
operation(j13o3,j13,m11,97).
operation(j13o4,j13,m3,20).
operation(j13o5,j13,m4,31).
operation(j13o6,j13,m7,33).
operation(j13o7,j13,m10,33).
operation(j13o8,j13,m1,77).
operation(j13o9,j13,m14,50).
operation(j13o10,j13,m5,80).
operation(j13o11,j13,m2,48).
operation(j13o12,j13,m12,90).
operation(j13o13,j13,m13,75).
operation(j13o14,j13,m8,96).
operation(j13o15,j13,m15,44).

operation(j14o1,j14,m9,28).
operation(j14o2,j14,m15,21).
operation(j14o3,j14,m5,51).
operation(j14o4,j14,m14,75).
operation(j14o5,j14,m6,17).
operation(j14o6,j14,m7,89).
operation(j14o7,j14,m10,59).
operation(j14o8,j14,m2,56).
operation(j14o9,j14,m13,63).
operation(j14o10,j14,m8,18).
operation(j14o11,j14,m12,17).
operation(j14o12,j14,m11,30).
operation(j14o13,j14,m4,16).
operation(j14o14,j14,m3,7).
operation(j14o15,j14,m1,35).

operation(j15o1,j15,m11,57).
operation(j15o2,j15,m9,16).
operation(j15o3,j15,m13,42).
operation(j15o4,j15,m7,34).
operation(j15o5,j15,m5,37).
operation(j15o6,j15,m2,26).
operation(j15o7,j15,m14,68).
operation(j15o8,j15,m15,73).
operation(j15o9,j15,m12,5).
operation(j15o10,j15,m1,8).
operation(j15o11,j15,m8,12).
operation(j15o12,j15,m4,87).
operation(j15o13,j15,m3,83).
operation(j15o14,j15,m10,20).
operation(j15o15,j15,m6,97).

% precedes_job(I,K): I immediately precedes K within the same job
precedes_job(j1o1,j1o2). precedes_job(j1o2,j1o3). precedes_job(j1o3,j1o4). precedes_job(j1o4,j1o5). precedes_job(j1o5,j1o6). precedes_job(j1o6,j1o7). precedes_job(j1o7,j1o8). precedes_job(j1o8,j1o9). precedes_job(j1o9,j1o10). precedes_job(j1o10,j1o11). precedes_job(j1o11,j1o12). precedes_job(j1o12,j1o13). precedes_job(j1o13,j1o14). precedes_job(j1o14,j1o15).
precedes_job(j2o1,j2o2). precedes_job(j2o2,j2o3). precedes_job(j2o3,j2o4). precedes_job(j2o4,j2o5). precedes_job(j2o5,j2o6). precedes_job(j2o6,j2o7). precedes_job(j2o7,j2o8). precedes_job(j2o8,j2o9). precedes_job(j2o9,j2o10). precedes_job(j2o10,j2o11). precedes_job(j2o11,j2o12). precedes_job(j2o12,j2o13). precedes_job(j2o13,j2o14). precedes_job(j2o14,j2o15).
precedes_job(j3o1,j3o2). precedes_job(j3o2,j3o3). precedes_job(j3o3,j3o4). precedes_job(j3o4,j3o5). precedes_job(j3o5,j3o6). precedes_job(j3o6,j3o7). precedes_job(j3o7,j3o8). precedes_job(j3o8,j3o9). precedes_job(j3o9,j3o10). precedes_job(j3o10,j3o11). precedes_job(j3o11,j3o12). precedes_job(j3o12,j3o13). precedes_job(j3o13,j3o14). precedes_job(j3o14,j3o15).
precedes_job(j4o1,j4o2). precedes_job(j4o2,j4o3). precedes_job(j4o3,j4o4). precedes_job(j4o4,j4o5). precedes_job(j4o5,j4o6). precedes_job(j4o6,j4o7). precedes_job(j4o7,j4o8). precedes_job(j4o8,j4o9). precedes_job(j4o9,j4o10). precedes_job(j4o10,j4o11). precedes_job(j4o11,j4o12). precedes_job(j4o12,j4o13). precedes_job(j4o13,j4o14). precedes_job(j4o14,j4o15).
precedes_job(j5o1,j5o2). precedes_job(j5o2,j5o3). precedes_job(j5o3,j5o4). precedes_job(j5o4,j5o5). precedes_job(j5o5,j5o6). precedes_job(j5o6,j5o7). precedes_job(j5o7,j5o8). precedes_job(j5o8,j5o9). precedes_job(j5o9,j5o10). precedes_job(j5o10,j5o11). precedes_job(j5o11,j5o12). precedes_job(j5o12,j5o13). precedes_job(j5o13,j5o14). precedes_job(j5o14,j5o15).
precedes_job(j6o1,j6o2). precedes_job(j6o2,j6o3). precedes_job(j6o3,j6o4). precedes_job(j6o4,j6o5). precedes_job(j6o5,j6o6). precedes_job(j6o6,j6o7). precedes_job(j6o7,j6o8). precedes_job(j6o8,j6o9). precedes_job(j6o9,j6o10). precedes_job(j6o10,j6o11). precedes_job(j6o11,j6o12). precedes_job(j6o12,j6o13). precedes_job(j6o13,j6o14). precedes_job(j6o14,j6o15).
precedes_job(j7o1,j7o2). precedes_job(j7o2,j7o3). precedes_job(j7o3,j7o4). precedes_job(j7o4,j7o5). precedes_job(j7o5,j7o6). precedes_job(j7o6,j7o7). precedes_job(j7o7,j7o8). precedes_job(j7o8,j7o9). precedes_job(j7o9,j7o10). precedes_job(j7o10,j7o11). precedes_job(j7o11,j7o12). precedes_job(j7o12,j7o13). precedes_job(j7o13,j7o14). precedes_job(j7o14,j7o15).
precedes_job(j8o1,j8o2). precedes_job(j8o2,j8o3). precedes_job(j8o3,j8o4). precedes_job(j8o4,j8o5). precedes_job(j8o5,j8o6). precedes_job(j8o6,j8o7). precedes_job(j8o7,j8o8). precedes_job(j8o8,j8o9). precedes_job(j8o9,j8o10). precedes_job(j8o10,j8o11). precedes_job(j8o11,j8o12). precedes_job(j8o12,j8o13). precedes_job(j8o13,j8o14). precedes_job(j8o14,j8o15).
precedes_job(j9o1,j9o2). precedes_job(j9o2,j9o3). precedes_job(j9o3,j9o4). precedes_job(j9o4,j9o5). precedes_job(j9o5,j9o6). precedes_job(j9o6,j9o7). precedes_job(j9o7,j9o8). precedes_job(j9o8,j9o9). precedes_job(j9o9,j9o10). precedes_job(j9o10,j9o11). precedes_job(j9o11,j9o12). precedes_job(j9o12,j9o13). precedes_job(j9o13,j9o14). precedes_job(j9o14,j9o15).
precedes_job(j10o1,j10o2). precedes_job(j10o2,j10o3). precedes_job(j10o3,j10o4). precedes_job(j10o4,j10o5). precedes_job(j10o5,j10o6). precedes_job(j10o6,j10o7). precedes_job(j10o7,j10o8). precedes_job(j10o8,j10o9). precedes_job(j10o9,j10o10). precedes_job(j10o10,j10o11). precedes_job(j10o11,j10o12). precedes_job(j10o12,j10o13). precedes_job(j10o13,j10o14). precedes_job(j10o14,j10o15).
precedes_job(j11o1,j11o2). precedes_job(j11o2,j11o3). precedes_job(j11o3,j11o4). precedes_job(j11o4,j11o5). precedes_job(j11o5,j11o6). precedes_job(j11o6,j11o7). precedes_job(j11o7,j11o8). precedes_job(j11o8,j11o9). precedes_job(j11o9,j11o10). precedes_job(j11o10,j11o11). precedes_job(j11o11,j11o12). precedes_job(j11o12,j11o13). precedes_job(j11o13,j11o14). precedes_job(j11o14,j11o15).
precedes_job(j12o1,j12o2). precedes_job(j12o2,j12o3). precedes_job(j12o3,j12o4). precedes_job(j12o4,j12o5). precedes_job(j12o5,j12o6). precedes_job(j12o6,j12o7). precedes_job(j12o7,j12o8). precedes_job(j12o8,j12o9). precedes_job(j12o9,j12o10). precedes_job(j12o10,j12o11). precedes_job(j12o11,j12o12). precedes_job(j12o12,j12o13). precedes_job(j12o13,j12o14). precedes_job(j12o14,j12o15).
precedes_job(j13o1,j13o2). precedes_job(j13o2,j13o3). precedes_job(j13o3,j13o4). precedes_job(j13o4,j13o5). precedes_job(j13o5,j13o6). precedes_job(j13o6,j13o7). precedes_job(j13o7,j13o8). precedes_job(j13o8,j13o9). precedes_job(j13o9,j13o10). precedes_job(j13o10,j13o11). precedes_job(j13o11,j13o12). precedes_job(j13o12,j13o13). precedes_job(j13o13,j13o14). precedes_job(j13o14,j13o15).
precedes_job(j14o1,j14o2). precedes_job(j14o2,j14o3). precedes_job(j14o3,j14o4). precedes_job(j14o4,j14o5). precedes_job(j14o5,j14o6). precedes_job(j14o6,j14o7). precedes_job(j14o7,j14o8). precedes_job(j14o8,j14o9). precedes_job(j14o9,j14o10). precedes_job(j14o10,j14o11). precedes_job(j14o11,j14o12). precedes_job(j14o12,j14o13). precedes_job(j14o13,j14o14). precedes_job(j14o14,j14o15).
precedes_job(j15o1,j15o2). precedes_job(j15o2,j15o3). precedes_job(j15o3,j15o4). precedes_job(j15o4,j15o5). precedes_job(j15o5,j15o6). precedes_job(j15o6,j15o7). precedes_job(j15o7,j15o8). precedes_job(j15o8,j15o9). precedes_job(j15o9,j15o10). precedes_job(j15o10,j15o11). precedes_job(j15o11,j15o12). precedes_job(j15o12,j15o13). precedes_job(j15o13,j15o14). precedes_job(j15o14,j15o15).

% Rush order additions
job(j16). job(j17).
operation(j16o1,j16,m3,45).
operation(j16o2,j16,m8,60).
operation(j16o3,j16,m12,35).
operation(j16o4,j16,m1,55).
operation(j16o5,j16,m10,40).
precedes_job(j16o1,j16o2).
precedes_job(j16o2,j16o3).
precedes_job(j16o3,j16o4).
precedes_job(j16o4,j16o5).
operation(j17o1,j17,m5,70).
operation(j17o2,j17,m2,50).
operation(j17o3,j17,m14,65).
operation(j17o4,j17,m7,45).
operation(j17o5,j17,m9,80).
operation(j17o6,j17,m11,55).
precedes_job(j17o1,j17o2).
precedes_job(j17o2,j17o3).
precedes_job(j17o3,j17o4).
precedes_job(j17o4,j17o5).
precedes_job(j17o5,j17o6).
