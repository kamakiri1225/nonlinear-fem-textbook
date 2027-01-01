package L05_Parts "第5章：部品にまとめる。計算するのは Step5_Parts"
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

  model PowerUnit "動力。電池とモーターをまとめた部品"
    parameter Modelica.Units.SI.Voltage V = 2.6 "電池の電圧";
    parameter Modelica.Units.SI.Resistance R = 3/6.7 "モーターの巻線の抵抗";
    parameter Real K(unit = "N.m/A") = 1.17579e-3 "モーターの定数（トルクチューン2）";
    parameter Modelica.Units.SI.Current I0 = 0.43 "空転の電流";
    Modelica.Mechanics.Rotational.Interfaces.Flange_b flange "モーターの軸。ギヤへつなぐ口" annotation(Placement(transformation(origin = {110, 0}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {100, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Electrical.Analog.Sources.ConstantVoltage battery(V = V) "電池2本" annotation(Placement(transformation(origin = {-86, 0}, extent = {{-17, -17}, {17, 17}}, rotation = -90)));
    Modelica.Electrical.Analog.Basic.Resistor Rb(R = 0.10) "電池と接点の抵抗" annotation(Placement(transformation(origin = {-52, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.Ground ground annotation(Placement(transformation(origin = {-86, -66}, extent = {{-12, -12}, {12, 12}})));
    Modelica.Electrical.Analog.Basic.Resistor Rm(R = R) "モーターの抵抗" annotation(Placement(transformation(origin = {4, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.RotationalEMF emf(k = K) "電流とトルク、回転数と電圧の変換" annotation(Placement(transformation(origin = {16, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Components.Inertia rotor(J = 1.5e-7) "回転子" annotation(Placement(transformation(origin = {66, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Sources.ConstantTorque brush(tau_constant = -K*I0) "空転の損失" annotation(Placement(transformation(origin = {54, -52}, extent = {{-14, -14}, {14, 14}})));
  equation
    connect(battery.p, Rb.p) annotation(Line(points = {{-86, 17}, {-86, 48}, {-69, 48}}, color = {0, 0, 255}));
    connect(Rb.n, Rm.p) annotation(Line(points = {{-35, 48}, {-13, 48}}, color = {0, 0, 255}));
    connect(Rm.n, emf.p) annotation(Line(points = {{21, 48}, {21, 30}, {16, 30}, {16, 18}}, color = {0, 0, 255}));
    connect(emf.n, battery.n) annotation(Line(points = {{16, -18}, {16, -28}, {-86, -28}, {-86, -17}}, color = {0, 0, 255}));
    connect(battery.n, ground.p) annotation(Line(points = {{-86, -17}, {-86, -54}}, color = {0, 0, 255}));
    connect(emf.flange, rotor.flange_a) annotation(Line(points = {{34, 0}, {48, 0}}));
    connect(brush.flange, rotor.flange_b) annotation(Line(points = {{68, -52}, {90, -52}, {90, 0}, {84, 0}}));
    connect(rotor.flange_b, flange) annotation(Line(points = {{84, 0}, {110, 0}}));
    annotation(Diagram(coordinateSystem(extent = {{-120, -100}, {120, 100}})), Icon(graphics = {Rectangle(extent = {{-100, 60}, {100, -60}}, lineColor = {198, 40, 40}, lineThickness = 1, fillColor = {255, 235, 235}, fillPattern = FillPattern.Solid), Text(extent = {{-95, 50}, {95, -5}}, textColor = {198, 40, 40}, textString = "動力"), Text(extent = {{-95, -10}, {95, -50}}, textColor = {80, 80, 80}, textString = "V=%V"), Text(extent = {{-100, 100}, {100, 66}}, textColor = {0, 0, 255}, textString = "%name")}));
  end PowerUnit;

  model Chassis "車体。ギヤ、タイヤ、重さ、直線の抵抗をまとめた部品"
    parameter Real ratio = 4 "ギヤ比";
    parameter Modelica.Units.SI.Radius r = 0.015 "タイヤの半径";
    parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ";
    Modelica.Mechanics.Rotational.Interfaces.Flange_a shaft "モーターの軸をつなぐ口" annotation(Placement(transformation(origin = {-110, 0}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {-100, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.Translational.Interfaces.Flange_b body "車体。コースの抵抗をつなぐ口" annotation(Placement(transformation(origin = {110, -50}, extent = {{-10, -10}, {10, 10}}), iconTransformation(origin = {100, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.Rotational.Components.LossyGear gear(ratio = ratio, lossTable = [0, 0.8, 0.8, 0, 0]) "ギヤ比4、効率0.8" annotation(Placement(transformation(origin = {-72, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Rotational.Components.IdealRollingWheel tire(radius = r) "タイヤ（直径30 mm）" annotation(Placement(transformation(origin = {-22, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Translational.Components.Mass car(m = m + 0.010, s(start = 0, fixed = true), v(start = 0, fixed = true)) "車の重さ＋タイヤの回転分10 g" annotation(Placement(transformation(origin = {30, 0}, extent = {{-19, -19}, {19, 19}})));
    Modelica.Mechanics.Translational.Sources.QuadraticSpeedDependentForce air(f_nominal = -0.5*1.2*0.00263*25, ForceDirection = false, v_nominal = 5) "空気抵抗（OpenFOAMの結果）" annotation(Placement(transformation(origin = {104, 57}, extent = {{17, -17}, {-17, 17}})));
    Modelica.Mechanics.Translational.Sources.ConstantForce rolling(f_constant = -0.03*m*9.81) "転がり抵抗" annotation(Placement(transformation(origin = {104, 0}, extent = {{17, -17}, {-17, 17}})));
  equation
    connect(shaft, gear.flange_a) annotation(Line(points = {{-110, 0}, {-92, 0}}));
    connect(gear.flange_b, tire.flangeR) annotation(Line(points = {{-52, 0}, {-42, 0}}));
    connect(tire.flangeT, car.flange_a) annotation(Line(points = {{-2, 0}, {11, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, rolling.flange) annotation(Line(points = {{49, 0}, {87, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, air.flange) annotation(Line(points = {{49, 0}, {68, 0}, {68, 57}, {87, 57}}, color = {0, 127, 0}));
    connect(car.flange_b, body) annotation(Line(points = {{49, 0}, {68, 0}, {68, -50}, {110, -50}}, color = {0, 127, 0}));
    annotation(Diagram(coordinateSystem(extent = {{-120, -100}, {130, 100}})), Icon(graphics = {Rectangle(extent = {{-100, 60}, {100, -60}}, lineColor = {0, 121, 107}, lineThickness = 1, fillColor = {225, 245, 240}, fillPattern = FillPattern.Solid), Text(extent = {{-95, 50}, {95, -5}}, textColor = {0, 121, 107}, textString = "車体"), Text(extent = {{-95, -10}, {95, -50}}, textColor = {80, 80, 80}, textString = "ギヤ比 %ratio"), Text(extent = {{-100, 100}, {100, 66}}, textColor = {0, 0, 255}, textString = "%name")}));
  end Chassis;

  model Step5_Parts "第5章：まとめた部品3つで、第4章と同じ周回コースを走らせる"
    parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ。車体とコースの両方に渡す";
    PowerUnit power "動力" annotation(Placement(transformation(origin = {-70, 0}, extent = {{-25, -25}, {25, 25}})));
    Chassis chassis(m = m) "車体" annotation(Placement(transformation(origin = {5, 0}, extent = {{-25, -25}, {25, 25}})));
    CourseResistance course(m = m) "コーナーの抵抗" annotation(Placement(transformation(origin = {78, 0}, extent = {{-20, -20}, {20, 20}})));
  equation
    connect(power.flange, chassis.shaft) annotation(Line(points = {{-45, 0}, {-20, 0}}));
    connect(chassis.body, course.flange) annotation(Line(points = {{30, 0}, {58, 0}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 16, Tolerance = 1e-7, Interval = 0.01), Diagram(coordinateSystem(extent = {{-110, -50}, {110, 50}})));
  end Step5_Parts;
  annotation(uses(Modelica(version = "4.1.0")));
end L05_Parts;
