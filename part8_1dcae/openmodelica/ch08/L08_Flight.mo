package L08_Flight "第8章：空中。計算するのは Step8_Flight"
  model Step8_Flight "第8章：ジャンプの飛行。台を離れた瞬間の速さと傾きを与えて飛ばす"
    inner Modelica.Mechanics.MultiBody.World world(n = {0, 0, -1}) "重力。下向きは −z" annotation(Placement(transformation(origin = {-80, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Prismatic moveX(n = {1, 0, 0}, s(start = 8.680, fixed = true), v(start = 5.847, fixed = true)) "前後の動き" annotation(Placement(transformation(origin = {-34, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Prismatic moveZ(n = {0, 0, 1}, s(start = 0.117, fixed = true), v(start = 0.775, fixed = true)) "上下の動き" annotation(Placement(transformation(origin = {10, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Revolute pitch(n = {0, -1, 0}, phi(start = 0.1312, fixed = true), w(start = -1.315, fixed = true)) "前後の傾き" annotation(Placement(transformation(origin = {54, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Parts.Body body(r_CM = {0, 0, 0}, m = 0.125, I_22 = 2.7e-4) "車体" annotation(Placement(transformation(origin = {98, 0}, extent = {{-17, -17}, {17, 17}}, rotation = 0)));
  equation
    connect(world.frame_b, moveX.frame_a) annotation(Line(points = {{-63, 0}, {-51, 0}}, color = {95, 95, 95}));
    connect(moveX.frame_b, moveZ.frame_a) annotation(Line(points = {{-17, 0}, {-7, 0}}, color = {95, 95, 95}));
    connect(moveZ.frame_b, pitch.frame_a) annotation(Line(points = {{27, 0}, {37, 0}}, color = {95, 95, 95}));
    connect(pitch.frame_b, body.frame_a) annotation(Line(points = {{71, 0}, {81, 0}}, color = {95, 95, 95}));
    annotation(experiment(StartTime = 0, StopTime = 0.235, Tolerance = 1e-7, Interval = 0.001), Diagram(coordinateSystem(extent = {{-110, -60}, {120, 60}})));
  end Step8_Flight;
  annotation(uses(Modelica(version = "4.1.0")));
end L08_Flight;
