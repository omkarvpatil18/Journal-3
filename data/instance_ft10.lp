% ============================================================
% instance_ft10.lp -- FT10 benchmark (Fisher & Thompson 1963)
% Source: OR-Library, cross-verified against JSPLIB, CS540
% (Colorado State), and multiple published results tables.
% Known optimal makespan: 930.
% ============================================================

job(j1). job(j2). job(j3). job(j4). job(j5). job(j6). job(j7). job(j8). job(j9). job(j10).
machine(m1). machine(m2). machine(m3). machine(m4). machine(m5). machine(m6). machine(m7). machine(m8). machine(m9). machine(m10).

operation(j1o1,j1,m1,29).
operation(j1o2,j1,m2,78).
operation(j1o3,j1,m3,9).
operation(j1o4,j1,m4,36).
operation(j1o5,j1,m5,49).
operation(j1o6,j1,m6,11).
operation(j1o7,j1,m7,62).
operation(j1o8,j1,m8,56).
operation(j1o9,j1,m9,44).
operation(j1o10,j1,m10,21).

operation(j2o1,j2,m1,43).
operation(j2o2,j2,m3,90).
operation(j2o3,j2,m5,75).
operation(j2o4,j2,m10,11).
operation(j2o5,j2,m4,69).
operation(j2o6,j2,m2,28).
operation(j2o7,j2,m7,46).
operation(j2o8,j2,m6,46).
operation(j2o9,j2,m8,72).
operation(j2o10,j2,m9,30).

operation(j3o1,j3,m2,91).
operation(j3o2,j3,m1,85).
operation(j3o3,j3,m4,39).
operation(j3o4,j3,m3,74).
operation(j3o5,j3,m9,90).
operation(j3o6,j3,m6,10).
operation(j3o7,j3,m8,12).
operation(j3o8,j3,m7,89).
operation(j3o9,j3,m10,45).
operation(j3o10,j3,m5,33).

operation(j4o1,j4,m2,81).
operation(j4o2,j4,m3,95).
operation(j4o3,j4,m1,71).
operation(j4o4,j4,m5,99).
operation(j4o5,j4,m7,9).
operation(j4o6,j4,m9,52).
operation(j4o7,j4,m8,85).
operation(j4o8,j4,m4,98).
operation(j4o9,j4,m10,22).
operation(j4o10,j4,m6,43).

operation(j5o1,j5,m3,14).
operation(j5o2,j5,m1,6).
operation(j5o3,j5,m2,22).
operation(j5o4,j5,m6,61).
operation(j5o5,j5,m4,26).
operation(j5o6,j5,m5,69).
operation(j5o7,j5,m9,21).
operation(j5o8,j5,m8,49).
operation(j5o9,j5,m10,72).
operation(j5o10,j5,m7,53).

operation(j6o1,j6,m3,84).
operation(j6o2,j6,m2,2).
operation(j6o3,j6,m6,52).
operation(j6o4,j6,m4,95).
operation(j6o5,j6,m9,48).
operation(j6o6,j6,m10,72).
operation(j6o7,j6,m1,47).
operation(j6o8,j6,m7,65).
operation(j6o9,j6,m5,6).
operation(j6o10,j6,m8,25).

operation(j7o1,j7,m2,46).
operation(j7o2,j7,m1,37).
operation(j7o3,j7,m4,61).
operation(j7o4,j7,m3,13).
operation(j7o5,j7,m7,32).
operation(j7o6,j7,m6,21).
operation(j7o7,j7,m10,32).
operation(j7o8,j7,m9,89).
operation(j7o9,j7,m8,30).
operation(j7o10,j7,m5,55).

operation(j8o1,j8,m3,31).
operation(j8o2,j8,m1,86).
operation(j8o3,j8,m2,46).
operation(j8o4,j8,m6,74).
operation(j8o5,j8,m4,32).
operation(j8o6,j8,m7,88).
operation(j8o7,j8,m10,19).
operation(j8o8,j8,m9,48).
operation(j8o9,j8,m8,36).
operation(j8o10,j8,m5,79).

operation(j9o1,j9,m1,76).
operation(j9o2,j9,m2,69).
operation(j9o3,j9,m4,76).
operation(j9o4,j9,m6,51).
operation(j9o5,j9,m3,85).
operation(j9o6,j9,m10,11).
operation(j9o7,j9,m7,40).
operation(j9o8,j9,m8,89).
operation(j9o9,j9,m5,26).
operation(j9o10,j9,m9,74).

operation(j10o1,j10,m2,85).
operation(j10o2,j10,m1,13).
operation(j10o3,j10,m3,61).
operation(j10o4,j10,m7,7).
operation(j10o5,j10,m9,64).
operation(j10o6,j10,m10,76).
operation(j10o7,j10,m6,47).
operation(j10o8,j10,m4,52).
operation(j10o9,j10,m5,90).
operation(j10o10,j10,m8,45).

% precedes_job(I,K): I immediately precedes K within the same job
precedes_job(j1o1,j1o2). precedes_job(j1o2,j1o3). precedes_job(j1o3,j1o4). precedes_job(j1o4,j1o5). precedes_job(j1o5,j1o6). precedes_job(j1o6,j1o7). precedes_job(j1o7,j1o8). precedes_job(j1o8,j1o9). precedes_job(j1o9,j1o10).
precedes_job(j2o1,j2o2). precedes_job(j2o2,j2o3). precedes_job(j2o3,j2o4). precedes_job(j2o4,j2o5). precedes_job(j2o5,j2o6). precedes_job(j2o6,j2o7). precedes_job(j2o7,j2o8). precedes_job(j2o8,j2o9). precedes_job(j2o9,j2o10).
precedes_job(j3o1,j3o2). precedes_job(j3o2,j3o3). precedes_job(j3o3,j3o4). precedes_job(j3o4,j3o5). precedes_job(j3o5,j3o6). precedes_job(j3o6,j3o7). precedes_job(j3o7,j3o8). precedes_job(j3o8,j3o9). precedes_job(j3o9,j3o10).
precedes_job(j4o1,j4o2). precedes_job(j4o2,j4o3). precedes_job(j4o3,j4o4). precedes_job(j4o4,j4o5). precedes_job(j4o5,j4o6). precedes_job(j4o6,j4o7). precedes_job(j4o7,j4o8). precedes_job(j4o8,j4o9). precedes_job(j4o9,j4o10).
precedes_job(j5o1,j5o2). precedes_job(j5o2,j5o3). precedes_job(j5o3,j5o4). precedes_job(j5o4,j5o5). precedes_job(j5o5,j5o6). precedes_job(j5o6,j5o7). precedes_job(j5o7,j5o8). precedes_job(j5o8,j5o9). precedes_job(j5o9,j5o10).
precedes_job(j6o1,j6o2). precedes_job(j6o2,j6o3). precedes_job(j6o3,j6o4). precedes_job(j6o4,j6o5). precedes_job(j6o5,j6o6). precedes_job(j6o6,j6o7). precedes_job(j6o7,j6o8). precedes_job(j6o8,j6o9). precedes_job(j6o9,j6o10).
precedes_job(j7o1,j7o2). precedes_job(j7o2,j7o3). precedes_job(j7o3,j7o4). precedes_job(j7o4,j7o5). precedes_job(j7o5,j7o6). precedes_job(j7o6,j7o7). precedes_job(j7o7,j7o8). precedes_job(j7o8,j7o9). precedes_job(j7o9,j7o10).
precedes_job(j8o1,j8o2). precedes_job(j8o2,j8o3). precedes_job(j8o3,j8o4). precedes_job(j8o4,j8o5). precedes_job(j8o5,j8o6). precedes_job(j8o6,j8o7). precedes_job(j8o7,j8o8). precedes_job(j8o8,j8o9). precedes_job(j8o9,j8o10).
precedes_job(j9o1,j9o2). precedes_job(j9o2,j9o3). precedes_job(j9o3,j9o4). precedes_job(j9o4,j9o5). precedes_job(j9o5,j9o6). precedes_job(j9o6,j9o7). precedes_job(j9o7,j9o8). precedes_job(j9o8,j9o9). precedes_job(j9o9,j9o10).
precedes_job(j10o1,j10o2). precedes_job(j10o2,j10o3). precedes_job(j10o3,j10o4). precedes_job(j10o4,j10o5). precedes_job(j10o5,j10o6). precedes_job(j10o6,j10o7). precedes_job(j10o7,j10o8). precedes_job(j10o8,j10o9). precedes_job(j10o9,j10o10).
