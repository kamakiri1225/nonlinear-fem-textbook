package L05_Landing "第5章：着地。計算するのは Step5_Landing"
  model Step5_Landing "第5章：着地。10 cmの高さから落とし、タイヤのばねと減衰で跳ねさせる"
    Modelica.Mechanics.Translational.Components.Fixed road(s0 = 0) "路面" annotation(Placement(transformation(origin = {-70, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.Translational.Components.ElastoGap tire4(c = 8000, d = 10, s_rel0 = 0) "タイヤ4本。離れると力が0になるばねと減衰" annotation(Placement(transformation(origin = {-20, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.Translational.Components.Mass car(m = 0.125, s(start = 0.10, fixed = true), v(start = 0, fixed = true)) "車の重さ。sは上向き" annotation(Placement(transformation(origin = {30, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.Translational.Sources.ConstantForce gravity(f_constant = -0.125*9.81) "重力" annotation(Placement(transformation(origin = {80, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 180)));
  equation
    connect(road.flange, tire4.flange_a) annotation(Line(points = {{-70, 0}, {-37, 0}}, color = {0, 127, 0}));
    connect(tire4.flange_b, car.flange_a) annotation(Line(points = {{-3, 0}, {13, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, gravity.flange) annotation(Line(points = {{47, 0}, {63, 0}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 1, Tolerance = 1e-7, Interval = 0.0005), Diagram(coordinateSystem(extent = {{-100, -60}, {110, 60}})));
  end Step5_Landing;
  annotation(uses(Modelica(version = "4.1.0")));
end L05_Landing;
