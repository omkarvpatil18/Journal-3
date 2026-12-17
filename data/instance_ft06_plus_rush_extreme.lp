% ============================================================
% instance_ft06.lp -- FT06 benchmark (Fisher & Thompson 1963)
% Source: OR-Library. Known optimal makespan: 55.
% ============================================================

job(j1). job(j2). job(j3). job(j4). job(j5). job(j6).
machine(m1). machine(m2). machine(m3). machine(m4). machine(m5). machine(m6).

% operation(I,J,M,P): operation I, job J, machine M, duration P
operation(j1o1,j1,m3,1). operation(j1o2,j1,m1,3). operation(j1o3,j1,m2,6).
operation(j1o4,j1,m4,7). operation(j1o5,j1,m6,3). operation(j1o6,j1,m5,6).

operation(j2o1,j2,m2,8). operation(j2o2,j2,m3,5). operation(j2o3,j2,m5,10).
operation(j2o4,j2,m6,10). operation(j2o5,j2,m1,10). operation(j2o6,j2,m4,4).

operation(j3o1,j3,m3,5). operation(j3o2,j3,m4,4). operation(j3o3,j3,m6,8).
operation(j3o4,j3,m1,9). operation(j3o5,j3,m2,1). operation(j3o6,j3,m5,7).

operation(j4o1,j4,m2,5). operation(j4o2,j4,m1,5). operation(j4o3,j4,m3,5).
operation(j4o4,j4,m4,3). operation(j4o5,j4,m5,8). operation(j4o6,j4,m6,9).

operation(j5o1,j5,m3,9). operation(j5o2,j5,m2,3). operation(j5o3,j5,m5,5).
operation(j5o4,j5,m6,4). operation(j5o5,j5,m1,3). operation(j5o6,j5,m4,1).

operation(j6o1,j6,m2,3). operation(j6o2,j6,m4,3). operation(j6o3,j6,m6,9).
operation(j6o4,j6,m1,10). operation(j6o5,j6,m5,4). operation(j6o6,j6,m3,1).

% precedes_job(I,K): I immediately precedes K within the same job
precedes_job(j1o1,j1o2). precedes_job(j1o2,j1o3). precedes_job(j1o3,j1o4).
precedes_job(j1o4,j1o5). precedes_job(j1o5,j1o6).

precedes_job(j2o1,j2o2). precedes_job(j2o2,j2o3). precedes_job(j2o3,j2o4).
precedes_job(j2o4,j2o5). precedes_job(j2o5,j2o6).

precedes_job(j3o1,j3o2). precedes_job(j3o2,j3o3). precedes_job(j3o3,j3o4).
precedes_job(j3o4,j3o5). precedes_job(j3o5,j3o6).

precedes_job(j4o1,j4o2). precedes_job(j4o2,j4o3). precedes_job(j4o3,j4o4).
precedes_job(j4o4,j4o5). precedes_job(j4o5,j4o6).

precedes_job(j5o1,j5o2). precedes_job(j5o2,j5o3). precedes_job(j5o3,j5o4).
precedes_job(j5o4,j5o5). precedes_job(j5o5,j5o6).

precedes_job(j6o1,j6o2). precedes_job(j6o2,j6o3). precedes_job(j6o3,j6o4).
precedes_job(j6o4,j6o5). precedes_job(j6o5,j6o6).

% Rush order additions
job(j7). job(j8).
operation(j7o1,j7,m2,6).
operation(j7o2,j7,m5,4).
operation(j7o3,j7,m1,7).
operation(j7o4,j7,m6,5).
precedes_job(j7o1,j7o2).
precedes_job(j7o2,j7o3).
precedes_job(j7o3,j7o4).
operation(j8o1,j8,m3,8).
operation(j8o2,j8,m4,6).
operation(j8o3,j8,m6,9).
operation(j8o4,j8,m2,7).
operation(j8o5,j8,m1,5).
precedes_job(j8o1,j8o2).
precedes_job(j8o2,j8o3).
precedes_job(j8o3,j8o4).
precedes_job(j8o4,j8o5).
