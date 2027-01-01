package L10_Gear "第10章：ギヤ比の比較。計算するのは Step10_GearRace"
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

  model CarGear "1台分。第2章の車のギヤ比とタイヤの外径を、外から変えられるようにする"
    parameter Real ratio = 4.2 "ギヤ比（モーターの回転数÷タイヤの回転数）";
    parameter Modelica.Units.SI.Length D = 0.031 "タイヤの外径";
    extends Step2_Straight(gear(ratio = ratio), tire(radius = D/2));
    annotation(Icon(coordinateSystem(extent = {{-100, -100}, {100, 100}}), graphics = {
      Rectangle(extent = {{-90, 40}, {90, -30}}, lineColor = {31, 111, 178}, fillColor = {221, 235, 247}, fillPattern = FillPattern.Solid, lineThickness = 1, radius = 15),
      Ellipse(extent = {{-75, -5}, {-25, -55}}, fillColor = {60, 60, 60}, fillPattern = FillPattern.Solid), Ellipse(extent = {{25, -5}, {75, -55}}, fillColor = {60, 60, 60}, fillPattern = FillPattern.Solid),
      Text(extent = {{-85, 38}, {85, -2}}, textString = "%ratio : 1", textColor = {0, 0, 0}), Text(extent = {{-100, 90}, {100, 50}}, textString = "%name", textColor = {0, 0, 255})}));
  end CarGear;

  model Step10_GearRace "ギヤ比だけが違う3台を、同時にスタートさせる（3台ともトルクチューン2）"
    CarGear g35(ratio = 3.5) "3.5:1" annotation(Placement(transformation(origin = {-130, 0}, extent = {{-45, -45}, {45, 45}})));
    CarGear g42(ratio = 4.2) "4.2:1（キット）" annotation(Placement(transformation(origin = {0, 0}, extent = {{-45, -45}, {45, 45}})));
    CarGear g50(ratio = 5) "5:1" annotation(Placement(transformation(origin = {130, 0}, extent = {{-45, -45}, {45, 45}})));
    annotation(experiment(StartTime = 0, StopTime = 5, Tolerance = 1e-7, Interval = 0.005), Diagram(coordinateSystem(extent = {{-200, -80}, {200, 80}})));
  end Step10_GearRace;
  annotation(uses(Modelica(version = "4.1.0")));
end L10_Gear;
