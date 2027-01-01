package L06_Slope "第6章：上り坂と下り坂。計算するのは Step6_Slope"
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

  model Step6_Slope "第6章：上り坂と下り坂。長さ1.5 mで10 cm上り、1.5 mで10 cm下りる"
    extends Step2_Straight;
    Modelica.Mechanics.Translational.Sensors.PositionSensor dist "走った距離" annotation(Placement(transformation(origin = {10, -140}, extent = {{-14, -14}, {14, 14}}, rotation = 0)));
    Modelica.Blocks.Tables.CombiTable1Ds slope(table = [0, 0; 3, 0.10/1.5; 4.5, -0.10/1.5; 6, 0], smoothness = Modelica.Blocks.Types.Smoothness.ConstantSegments, extrapolation = Modelica.Blocks.Types.Extrapolation.HoldLastPoint) "距離 → sinβ（上りが＋、下りが−）" annotation(Placement(transformation(origin = {60, -140}, extent = {{-14, -14}, {14, 14}}, rotation = 0)));
    Modelica.Blocks.Math.Gain weight(k = -0.125*9.81) "−m g を掛ける" annotation(Placement(transformation(origin = {112, -140}, extent = {{-14, -14}, {14, 14}}, rotation = 0)));
    Modelica.Mechanics.Translational.Sources.Force grade "重さの、坂に沿う成分" annotation(Placement(transformation(origin = {160, -140}, extent = {{-14, -14}, {14, 14}}, rotation = 0)));
  equation
    connect(car.flange_b, dist.flange) annotation(Line(points = {{149, 0}, {154, 0}, {154, -98}, {-14, -98}, {-14, -140}, {-4, -140}}, color = {0, 127, 0}));
    connect(dist.s, slope.u) annotation(Line(points = {{25.4, -140}, {43.2, -140}}, color = {0, 0, 127}));
    connect(slope.y[1], weight.u) annotation(Line(points = {{75.4, -140}, {95.2, -140}}, color = {0, 0, 127}));
    connect(weight.y, grade.f) annotation(Line(points = {{127.4, -140}, {143.2, -140}}, color = {0, 0, 127}));
    connect(grade.flange, car.flange_b) annotation(Line(points = {{174, -140}, {184, -140}, {184, -98}, {154, -98}, {154, 0}, {149, 0}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 3.5, Tolerance = 1e-7, Interval = 0.001), Diagram(coordinateSystem(extent = {{-220, -170}, {240, 110}})));
  end Step6_Slope;
  annotation(uses(Modelica(version = "4.1.0")));
end L06_Slope;
