package L01_Motor "第1章：電池とモーター。計算するのは Step1_Motor"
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
  annotation(uses(Modelica(version = "4.1.0")));
end L01_Motor;
