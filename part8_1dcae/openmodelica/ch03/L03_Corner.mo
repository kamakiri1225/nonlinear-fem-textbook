package L03_Corner "第3章：コーナー。計算するのは Step3_Corner"
  model CourseResistance "カーブの抵抗。走った距離から曲率を表で引き、タイヤの横すべりとローラーの抵抗を出す（標準ライブラリの部品をまとめたもの）"
    Modelica.Mechanics.Translational.Interfaces.Flange_a flange "車体につなぐ口" annotation(Placement(transformation(origin = {-100, 0}, extent = {{-10, -10}, {10, 10}})));
    parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ";
    parameter Real mu = 0.5 "すべるタイヤの摩擦係数";
    parameter Modelica.Units.SI.Length a = 0.05483 "車の中心からタイヤまでの距離";
    parameter Real mu_r = 0.03 "ローラーの抵抗の係数";
    parameter Modelica.Units.SI.Length Ls = 1.62 "直線の長さ";
    parameter Modelica.Units.SI.Length R[3] = {0.6625, 0.5475, 0.4325} "3つのレーンの半径";
    final parameter Modelica.Units.SI.Length Lc[3] = R*Modelica.Constants.pi "半円の長さ";
    final parameter Modelica.Units.SI.Length L = 6*Ls + 2*sum(Lc) "1周の長さ";
    Modelica.Mechanics.Translational.Sensors.PositionSensor dist "走った距離" annotation(Placement(transformation(origin = {-70, 50}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Tables.CombiTable1Ds curve(table = [0, 0; Ls, 1/R[1]; Ls + Lc[1], 0; 2*Ls + Lc[1], 1/R[1]; 2*Ls + 2*Lc[1], 0; 3*Ls + 2*Lc[1], 1/R[2]; 3*Ls + 2*Lc[1] + Lc[2], 0; 4*Ls + 2*Lc[1] + Lc[2], 1/R[2]; 4*Ls + 2*Lc[1] + 2*Lc[2], 0; 5*Ls + 2*Lc[1] + 2*Lc[2], 1/R[3]; 5*Ls + 2*Lc[1] + 2*Lc[2] + Lc[3], 0; 6*Ls + 2*Lc[1] + 2*Lc[2] + Lc[3], 1/R[3]; L, 0], smoothness = Modelica.Blocks.Types.Smoothness.ConstantSegments, extrapolation = Modelica.Blocks.Types.Extrapolation.Periodic) "距離 → 曲率（1周ごとに繰り返す）" annotation(Placement(transformation(origin = {-30, 50}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.Translational.Sensors.SpeedSensor speed "速さ" annotation(Placement(transformation(origin = {-70, -10}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Product v2 "速さの2乗" annotation(Placement(transformation(origin = {-30, -10}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Gain roller(k = mu_r*m) "ローラーの転がり" annotation(Placement(transformation(origin = {0, -10}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Sources.Constant slip(k = mu*m*Modelica.Constants.g_n*a) "タイヤの横すべり" annotation(Placement(transformation(origin = {0, -50}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Add total "合計" annotation(Placement(transformation(origin = {30, -16}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Gain near0(k = 100) annotation(Placement(transformation(origin = {-30, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Tanh direction "止まっているときは0、走ると1" annotation(Placement(transformation(origin = {0, -80}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.MultiProduct times(nu = 3) "曲率×合計×向き" annotation(Placement(transformation(origin = {60, 20}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Math.Gain minus(k = -1) "抵抗なので負" annotation(Placement(transformation(origin = {60, -20}, extent = {{-8, -8}, {8, 8}}, rotation = -90)));
    Modelica.Mechanics.Translational.Sources.Force force "車体にかける" annotation(Placement(transformation(origin = {60, -55}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
    Real k(unit = "1/m") = curve.y[1] "曲率"; Integer lap = integer(dist.s/L) "走り終えた周回数"; Modelica.Units.SI.Position x = dist.s - lap*L "1周の中での位置";
  equation
    connect(flange, dist.flange) annotation(Line(points = {{-100, 0}, {-90, 0}, {-90, 50}, {-80, 50}}, color = {0, 127, 0}));
    connect(flange, speed.flange) annotation(Line(points = {{-100, 0}, {-90, 0}, {-90, -10}, {-80, -10}}, color = {0, 127, 0}));
    connect(dist.s, curve.u) annotation(Line(points = {{-59, 50}, {-42, 50}}, color = {0, 0, 127}));
    connect(speed.v, v2.u1) annotation(Line(points = {{-59, -10}, {-50, -10}, {-50, -4}, {-42, -4}}, color = {0, 0, 127}));
    connect(speed.v, v2.u2) annotation(Line(points = {{-59, -10}, {-50, -10}, {-50, -16}, {-42, -16}}, color = {0, 0, 127}));
    connect(v2.y, roller.u) annotation(Line(points = {{-19, -10}, {-12, -10}}, color = {0, 0, 127}));
    connect(roller.y, total.u1) annotation(Line(points = {{11, -10}, {18, -10}}, color = {0, 0, 127}));
    connect(slip.y, total.u2) annotation(Line(points = {{11, -50}, {14, -50}, {14, -22}, {18, -22}}, color = {0, 0, 127}));
    connect(speed.v, near0.u) annotation(Line(points = {{-59, -10}, {-50, -10}, {-50, -80}, {-42, -80}}, color = {0, 0, 127}));
    connect(near0.y, direction.u) annotation(Line(points = {{-19, -80}, {-12, -80}}, color = {0, 0, 127}));
    connect(curve.y[1], times.u[1]) annotation(Line(points = {{-19, 50}, {44, 50}, {44, 24}, {50, 24}}, color = {0, 0, 127}));
    connect(total.y, times.u[2]) annotation(Line(points = {{41, -16}, {44, -16}, {44, 20}, {50, 20}}, color = {0, 0, 127}));
    connect(direction.y, times.u[3]) annotation(Line(points = {{11, -80}, {47, -80}, {47, 16}, {50, 16}}, color = {0, 0, 127}));
    connect(times.y, minus.u) annotation(Line(points = {{71.7, 20}, {80, 20}, {80, 0}, {60, 0}, {60, -10.4}}, color = {0, 0, 127}));
    connect(minus.y, force.f) annotation(Line(points = {{60, -28.8}, {60, -43}}, color = {0, 0, 127}));
    connect(force.flange, flange) annotation(Line(points = {{60, -65}, {60, -95}, {-100, -95}, {-100, 0}}, color = {0, 127, 0}));
    annotation(Icon(graphics = {Rectangle(extent = {{-90, 60}, {90, -60}}, lineColor = {0, 127, 0}, fillColor = {235, 245, 235}, fillPattern = FillPattern.Solid, radius = 60, lineThickness = 1), Rectangle(extent = {{-62, 32}, {62, -32}}, lineColor = {0, 127, 0}, fillColor = {255, 255, 255}, fillPattern = FillPattern.Solid, radius = 32, lineThickness = 1), Text(extent = {{-150, 110}, {150, 70}}, textColor = {0, 0, 255}, textString = "%name")}));
  end CourseResistance;

  model Step1_Motor "第1章：電池とモーター。タイヤを浮かせて回したときの回転数"
    parameter Real K(unit = "N.m/A") = 1.17579e-3 "モーターの定数（トルクチューン2）";
    parameter Real I0(unit = "A") = 0.43 "空転の電流";
    Modelica.Electrical.Analog.Sources.ConstantVoltage battery(V = 2.6) "電池2本" annotation(Placement(transformation(origin = {-186, 0}, extent = {{-17, -17}, {17, 17}}, rotation = -90)));
    Modelica.Electrical.Analog.Basic.Resistor Rb(R = 0.10) "電池と接点の抵抗" annotation(Placement(transformation(origin = {-152, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.Ground ground annotation(Placement(transformation(origin = {-186, -66}, extent = {{-12, -12}, {12, 12}})));
    Modelica.Electrical.Analog.Basic.Resistor Rm(R = 3/6.7) "モーターの抵抗" annotation(Placement(transformation(origin = {-96, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.RotationalEMF emf(k = K) "電流とトルク、回転数と電圧の変換" annotation(Placement(transformation(origin = {-84, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Components.Inertia rotor(J = 1.5e-7) "回転子" annotation(Placement(transformation(origin = {-34, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Sources.ConstantTorque brush(tau_constant = -K*I0) "空転の損失" annotation(Placement(transformation(origin = {-46, -52}, extent = {{-14, -14}, {14, 14}})));
  equation
    connect(battery.p, Rb.p) annotation(Line(points = {{-186, 17}, {-186, 48}, {-169, 48}}, color = {0, 0, 255}));
    connect(Rb.n, Rm.p) annotation(Line(points = {{-135, 48}, {-113, 48}}, color = {0, 0, 255}));
    connect(Rm.n, emf.p) annotation(Line(points = {{-79, 48}, {-79, 30}, {-84, 30}, {-84, 18}}, color = {0, 0, 255}));
    connect(emf.n, battery.n) annotation(Line(points = {{-84, -18}, {-84, -28}, {-186, -28}, {-186, -17}}, color = {0, 0, 255}));
    connect(battery.n, ground.p) annotation(Line(points = {{-186, -17}, {-186, -54}}, color = {0, 0, 255}));
    connect(emf.flange, rotor.flange_a) annotation(Line(points = {{-66, 0}, {-52, 0}}));
    connect(brush.flange, rotor.flange_b) annotation(Line(points = {{-32, -52}, {-10, -52}, {-10, 0}, {-16, 0}}));
    annotation(experiment(StartTime = 0, StopTime = 0.5, Tolerance = 1e-7, Interval = 0.001), Diagram(coordinateSystem(extent = {{-220, -110}, {240, 110}})));
  end Step1_Motor;

  model Step2_Straight "第2章：ギヤ、タイヤ、車体、抵抗をつなぐ。直線を走らせる"
    extends Step1_Motor;
    Modelica.Mechanics.Rotational.Components.LossyGear gear(ratio = 4, lossTable = [0, 0.8, 0.8, 0, 0]) "ギヤ比4、効率0.8" annotation(Placement(transformation(origin = {28, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Rotational.Components.IdealRollingWheel tire(radius = 0.015) "タイヤ（直径30 mm）" annotation(Placement(transformation(origin = {78, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Translational.Components.Mass car(m = 0.135, s(start = 0, fixed = true), v(start = 0, fixed = true)) "車体125 g＋タイヤの回転分10 g" annotation(Placement(transformation(origin = {130, 0}, extent = {{-19, -19}, {19, 19}})));
    Modelica.Mechanics.Translational.Sources.QuadraticSpeedDependentForce air(f_nominal = -0.5*1.2*0.00263*25, ForceDirection = false, v_nominal = 5) "空気抵抗（OpenFOAMの結果）" annotation(Placement(transformation(origin = {204, 57}, extent = {{17, -17}, {-17, 17}})));
    Modelica.Mechanics.Translational.Sources.ConstantForce rolling(f_constant = -0.03*0.125*9.81) "転がり抵抗" annotation(Placement(transformation(origin = {204, 0}, extent = {{17, -17}, {-17, 17}})));
  equation
    connect(rotor.flange_b, gear.flange_a) annotation(Line(points = {{-16, 0}, {8, 0}}));
    connect(gear.flange_b, tire.flangeR) annotation(Line(points = {{48, 0}, {58, 0}}));
    connect(tire.flangeT, car.flange_a) annotation(Line(points = {{98, 0}, {111, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, rolling.flange) annotation(Line(points = {{149, 0}, {187, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, air.flange) annotation(Line(points = {{149, 0}, {168, 0}, {168, 57}, {187, 57}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 5, Tolerance = 1e-7, Interval = 0.005), Diagram(coordinateSystem(extent = {{-220, -110}, {240, 110}})));
  end Step2_Straight;

  model Step3_Corner "第3章：コーナーの抵抗をつなぐ。1周の時間を出す"
    extends Step2_Straight;
    CourseResistance course annotation(Placement(transformation(origin = {204, -62}, extent = {{-18, -18}, {18, 18}})));
  equation
    connect(car.flange_b, course.flange) annotation(Line(points = {{149, 0}, {168, 0}, {168, -62}, {186, -62}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 16, Tolerance = 1e-7, Interval = 0.01), Diagram(coordinateSystem(extent = {{-220, -110}, {240, 110}})));
  end Step3_Corner;
  annotation(uses(Modelica(version = "4.1.0")));
end L03_Corner;
