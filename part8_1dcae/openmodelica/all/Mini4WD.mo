package Mini4WD "ミニ四駆の1DCAE：電池からカーブの抵抗まで"
  package Steps "1から組む練習用。番号の順に組む"
    extends Modelica.Icons.ExamplesPackage;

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

    model Step4_Slope "第4章：上り坂と下り坂。長さ1.5 mで10 cm上り、1.5 mで10 cm下りる"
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
    end Step4_Slope;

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

    model Step6_Flight "第6章：ジャンプの飛行。台を離れた瞬間の速さと傾きを与えて飛ばす"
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
    end Step6_Flight;

    model Step9_Parts "第9章：まとめた部品3つで、第3章と同じ周回コースを走らせる"
      parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ。車体とコースの両方に渡す";
      PowerUnit power "動力" annotation(Placement(transformation(origin = {-70, 0}, extent = {{-25, -25}, {25, 25}})));
      Chassis chassis(m = m) "車体" annotation(Placement(transformation(origin = {5, 0}, extent = {{-25, -25}, {25, 25}})));
      CourseResistance course(m = m) "コーナーの抵抗" annotation(Placement(transformation(origin = {78, 0}, extent = {{-20, -20}, {20, 20}})));
    equation
      connect(power.flange, chassis.shaft) annotation(Line(points = {{-45, 0}, {-20, 0}}));
      connect(chassis.body, course.flange) annotation(Line(points = {{30, 0}, {58, 0}}, color = {0, 127, 0}));
      annotation(experiment(StartTime = 0, StopTime = 16, Tolerance = 1e-7, Interval = 0.01), Diagram(coordinateSystem(extent = {{-110, -50}, {110, 50}})));
    end Step9_Parts;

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
  end Steps;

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

  model Tire "1本のタイヤ。センサーと力の部品は標準ライブラリ。摩擦の式だけを埋め込む"
    Modelica.Mechanics.Rotational.Interfaces.Flange_a axle "車軸" annotation(Placement(transformation(origin = {-100, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.Translational.Interfaces.Flange_b body "車体" annotation(Placement(transformation(origin = {100, 0}, extent = {{-10, -10}, {10, 10}})));
    outer CourseResistance course "曲がり具合をもらう";
    parameter Real side = 1 "左カーブの外側（右）なら 1、内側（左）なら -1";
    parameter Real lon = 1 "前なら 1、後ろなら -1";
    parameter Modelica.Units.SI.Radius r = 0.015 "タイヤの半径";
    parameter Modelica.Units.SI.Length tr = 0.075 "左右のタイヤの間隔";
    parameter Modelica.Units.SI.Length wb = 0.080 "車軸の間隔";
    parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ";
    parameter Modelica.Units.SI.Length h = 0.020 "重心の高さ";
    parameter Modelica.Units.SI.Length dh = 0.002 "重心がローラーより高い分";
    Modelica.Units.SI.Force N "1輪にかかる荷重";
    parameter Real mu = 0.5 "摩擦係数";
    parameter Real front = 0.5 "止まっているとき、前の2輪にかかる荷重の割合（0.5 なら前後同じ）";
    parameter Real s0 = 0.05 "摩擦力が立ち上がるすべり率";
    Modelica.Mechanics.Rotational.Sensors.SpeedSensor spin "タイヤの回転の速さ" annotation(Placement(transformation(origin = {-60, 50}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.Translational.Sensors.SpeedSensor speed "車の速さ" annotation(Placement(transformation(origin = {50, 50}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
    Modelica.Mechanics.Translational.Sensors.AccSensor acc "車の加速度" annotation(Placement(transformation(origin = {50, 80}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
    Modelica.Mechanics.Rotational.Sources.Torque toAxle "車軸へのトルク" annotation(Placement(transformation(origin = {-50, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
    Modelica.Mechanics.Translational.Sources.Force toBody "車体を押す力" annotation(Placement(transformation(origin = {50, 0}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Units.SI.Velocity v = speed.v, sx "前後のすべり", sy "横のすべり", sa "すべりの大きさ";
    Modelica.Units.SI.Force F "摩擦力", Fx "前へ押す力", Fy "横の力";
    Real gx = 1 + side*tr/2*course.k "車体の速さに対する、タイヤの位置の前後の速さ";
    Real gy = lon*wb/2*course.k "同じく、横の速さ";
  equation
    connect(axle, spin.flange) annotation(Line(points = {{-100, 0}, {-80, 0}, {-80, 50}, {-70, 50}}, color = {0, 0, 0}));
    connect(axle, toAxle.flange) annotation(Line(points = {{-100, 0}, {-60, 0}}, color = {0, 0, 0}));
    connect(body, speed.flange) annotation(Line(points = {{100, 0}, {80, 0}, {80, 50}, {60, 50}}, color = {0, 127, 0}));
    connect(body, acc.flange) annotation(Line(points = {{100, 0}, {80, 0}, {80, 80}, {60, 80}}, color = {0, 127, 0}));
    connect(toBody.flange, body) annotation(Line(points = {{60, 0}, {100, 0}}, color = {0, 127, 0}));
    // ここから下が、標準ライブラリにないタイヤの摩擦の式
    N = max(0, m*Modelica.Constants.g_n/2*(0.5 + lon*(front - 0.5)) - lon*m*acc.a*h/(2*wb) + side*m*v^2*course.k*dh/(2*tr)) "静止時＋加減速の荷重移動＋カーブの荷重移動";
    sx = spin.w*r - gx*v;
    sy = -gy*v;
    sa = sqrt(sx^2 + sy^2 + 1e-10);
    F = mu*N*tanh(sa/(s0*sqrt(v^2 + 0.01)));
    Fx = F*sx/sa;
    Fy = F*sy/sa;
    toAxle.tau = -r*Fx;
    toBody.f = gx*Fx + gy*Fy;
    annotation(Icon(graphics = {Rectangle(extent = {{-90, 6}, {90, -6}}, lineColor = {90, 90, 90}, fillColor = {190, 190, 190}, fillPattern = FillPattern.HorizontalCylinder), Rectangle(extent = {{-50, 90}, {50, -90}}, lineColor = {20, 20, 20}, fillColor = {50, 50, 50}, fillPattern = FillPattern.HorizontalCylinder, radius = 22), Rectangle(extent = {{-62, 48}, {-50, -48}}, lineColor = {200, 160, 0}, fillColor = {255, 215, 0}, fillPattern = FillPattern.Solid), Text(extent = {{-150, 130}, {150, 98}}, textColor = {0, 0, 255}, textString = "%name")}), Diagram(graphics = {Rectangle(extent = {{-34, 24}, {34, -40}}, lineColor = {198, 40, 40}, lineThickness = 0.5), Text(extent = {{-34, 20}, {34, 0}}, textColor = {198, 40, 40}, textString = "摩擦の式"), Text(extent = {{-34, -8}, {34, -30}}, textColor = {198, 40, 40}, textString = "（埋め込み）")}));
  end Tire;

  model Lap "モーターのトルクから1周の速さを計算する"
    extends Modelica.Icons.Example;
    parameter Real K(unit = "N.m/A") = 1.17579e-3 "モーターの定数（トルクチューン2）";
    parameter Real I0(unit = "A") = 0.43 "空転の電流";
    Modelica.Electrical.Analog.Sources.ConstantVoltage battery(V = 2.6) "電池2本" annotation(Placement(transformation(origin = {-186, 0}, extent = {{-17, -17}, {17, 17}}, rotation = -90)));
    Modelica.Electrical.Analog.Basic.Resistor Rb(R = 0.10) "電池と接点の抵抗" annotation(Placement(transformation(origin = {-152, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.Ground ground annotation(Placement(transformation(origin = {-186, -66}, extent = {{-12, -12}, {12, 12}})));
    Modelica.Electrical.Analog.Basic.Resistor Rm(R = 3/6.7) "モーターの抵抗" annotation(Placement(transformation(origin = {-96, 48}, extent = {{-17, -17}, {17, 17}})));
    Modelica.Electrical.Analog.Basic.RotationalEMF emf(k = K) "電流とトルク、回転数と電圧の変換" annotation(Placement(transformation(origin = {-84, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Components.Inertia rotor(J = 1.5e-7) "回転子" annotation(Placement(transformation(origin = {-34, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Sources.ConstantTorque brush(tau_constant = -K*I0) "空転の損失" annotation(Placement(transformation(origin = {-46, -52}, extent = {{-14, -14}, {14, 14}})));
    Modelica.Mechanics.Rotational.Components.LossyGear gear(ratio = 4, lossTable = [0, 0.8, 0.8, 0, 0]) "ギヤ比4、効率0.8" annotation(Placement(transformation(origin = {28, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Rotational.Components.IdealRollingWheel tire(radius = 0.015) "タイヤ（直径30 mm）" annotation(Placement(transformation(origin = {78, 0}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Translational.Components.Mass car(m = 0.135, s(start = 0, fixed = true), v(start = 0, fixed = true)) "車体125 g＋タイヤの回転分10 g" annotation(Placement(transformation(origin = {130, 0}, extent = {{-19, -19}, {19, 19}})));
    Modelica.Mechanics.Translational.Sources.QuadraticSpeedDependentForce air(f_nominal = -0.5*1.2*0.00263*25, ForceDirection = false, v_nominal = 5) "空気抵抗（OpenFOAMの結果）" annotation(Placement(transformation(origin = {204, 57}, extent = {{17, -17}, {-17, 17}})));
    Modelica.Mechanics.Translational.Sources.ConstantForce rolling(f_constant = -0.03*0.125*9.81) "転がり抵抗" annotation(Placement(transformation(origin = {204, 0}, extent = {{17, -17}, {-17, 17}})));
    CourseResistance course annotation(Placement(transformation(origin = {204, -62}, extent = {{-18, -18}, {18, 18}})));
  equation
    connect(battery.p, Rb.p) annotation(Line(points = {{-186, 17}, {-186, 48}, {-169, 48}}, color = {0, 0, 255}));
    connect(Rb.n, Rm.p) annotation(Line(points = {{-135, 48}, {-113, 48}}, color = {0, 0, 255}));
    connect(Rm.n, emf.p) annotation(Line(points = {{-79, 48}, {-79, 30}, {-84, 30}, {-84, 18}}, color = {0, 0, 255}));
    connect(emf.n, battery.n) annotation(Line(points = {{-84, -18}, {-84, -28}, {-186, -28}, {-186, -17}}, color = {0, 0, 255}));
    connect(battery.n, ground.p) annotation(Line(points = {{-186, -17}, {-186, -54}}, color = {0, 0, 255}));
    connect(emf.flange, rotor.flange_a) annotation(Line(points = {{-66, 0}, {-52, 0}}));
    connect(brush.flange, rotor.flange_b) annotation(Line(points = {{-32, -52}, {-10, -52}, {-10, 0}, {-16, 0}}));
    connect(rotor.flange_b, gear.flange_a) annotation(Line(points = {{-16, 0}, {8, 0}}));
    connect(gear.flange_b, tire.flangeR) annotation(Line(points = {{48, 0}, {58, 0}}));
    connect(tire.flangeT, car.flange_a) annotation(Line(points = {{98, 0}, {111, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, rolling.flange) annotation(Line(points = {{149, 0}, {187, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, air.flange) annotation(Line(points = {{149, 0}, {168, 0}, {168, 57}, {187, 57}}, color = {0, 127, 0}));
    connect(car.flange_b, course.flange) annotation(Line(points = {{149, 0}, {168, 0}, {168, -62}, {186, -62}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 16, Tolerance = 1e-7, Interval = 0.01),
      Diagram(coordinateSystem(extent = {{-220, -110}, {240, 110}}), graphics = {
        Rectangle(extent = {{-212, 92}, {-130, -82}}, lineColor = {25, 118, 210}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{-212, 108}, {-130, 92}}, textColor = {25, 118, 210}, textString = "①電池", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{-122, 92}, {-4, -82}}, lineColor = {198, 40, 40}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{-122, 108}, {-4, 92}}, textColor = {198, 40, 40}, textString = "②モーター", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{2, 92}, {52, -82}}, lineColor = {120, 80, 20}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{-3, 108}, {57, 92}}, textColor = {120, 80, 20}, textString = "③ギヤ", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{56, 92}, {102, -82}}, lineColor = {80, 80, 80}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{49, 108}, {109, 92}}, textColor = {80, 80, 80}, textString = "④タイヤ", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{106, 92}, {154, -82}}, lineColor = {0, 121, 107}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{100, 108}, {160, 92}}, textColor = {0, 121, 107}, textString = "⑤車体", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{160, 92}, {236, -82}}, lineColor = {123, 31, 162}, pattern = LinePattern.Dash, lineThickness = 0.6), Text(extent = {{160, 108}, {236, 92}}, textColor = {123, 31, 162}, textString = "⑥抵抗", textStyle = {TextStyle.Bold}),
        Text(extent = {{-209, -9}, {-119, -19}}, textColor = {25, 118, 210}, textString = "電池2本", textStyle = {TextStyle.Bold}),
        Text(extent = {{-197, 81}, {-107, 71}}, textColor = {25, 118, 210}, textString = "電池の抵抗", textStyle = {TextStyle.Bold}),
        Text(extent = {{-141, 81}, {-51, 71}}, textColor = {198, 40, 40}, textString = "巻線の抵抗", textStyle = {TextStyle.Bold}),
        Text(extent = {{-143, -36}, {-53, -46}}, textColor = {198, 40, 40}, textString = "電流→トルク", textStyle = {TextStyle.Bold}),
        Text(extent = {{-79, 35}, {11, 25}}, textColor = {198, 40, 40}, textString = "回転子", textStyle = {TextStyle.Bold}),
        Text(extent = {{-91, -69}, {-1, -79}}, textColor = {198, 40, 40}, textString = "空転の損失", textStyle = {TextStyle.Bold}),
        Text(extent = {{-20, 39}, {70, 29}}, textColor = {120, 80, 20}, textString = "4:1", textStyle = {TextStyle.Bold}),
        Text(extent = {{29, 43}, {119, 33}}, textColor = {80, 80, 80}, textString = "φ30 mm", textStyle = {TextStyle.Bold}),
        Text(extent = {{79, 35}, {169, 25}}, textColor = {0, 121, 107}, textString = "125 g", textStyle = {TextStyle.Bold}),
        Text(extent = {{159, 90}, {249, 80}}, textColor = {123, 31, 162}, textString = "空気", textStyle = {TextStyle.Bold}),
        Text(extent = {{159, 33}, {249, 23}}, textColor = {123, 31, 162}, textString = "転がり", textStyle = {TextStyle.Bold}),
        Text(extent = {{159, -29}, {249, -39}}, textColor = {123, 31, 162}, textString = "カーブ", textStyle = {TextStyle.Bold})}));
  end Lap;
  model Lap4WD "4輪に分けたモデル：後ろの車軸からプロペラシャフトで前の車軸へ伝える"
    extends Modelica.Icons.Example;
    parameter Real K(unit = "N.m/A") = 1.17579e-3 "モーターの定数（トルクチューン2）";
    parameter Real I0(unit = "A") = 0.43 "空転の電流";
    Modelica.Electrical.Analog.Sources.ConstantVoltage battery(V = 2.6) "電池2本" annotation(Placement(transformation(origin = {-222, 0}, extent = {{-16, -16}, {16, 16}}, rotation = -90)));
    Modelica.Electrical.Analog.Basic.Resistor Rb(R = 0.10) "電池と接点の抵抗" annotation(Placement(transformation(origin = {-196, 52}, extent = {{-15, -15}, {15, 15}})));
    Modelica.Electrical.Analog.Basic.Ground ground annotation(Placement(transformation(origin = {-222, -58}, extent = {{-11, -11}, {11, 11}})));
    Modelica.Electrical.Analog.Basic.Resistor Rm(R = 3/6.7) "モーターの抵抗" annotation(Placement(transformation(origin = {-150, 52}, extent = {{-15, -15}, {15, 15}})));
    Modelica.Electrical.Analog.Basic.RotationalEMF emf(k = K) "電流とトルクの変換" annotation(Placement(transformation(origin = {-135, 0}, extent = {{-16, -16}, {16, 16}})));
    Modelica.Mechanics.Rotational.Components.Inertia rotor(J = 1.5e-7) "回転子" annotation(Placement(transformation(origin = {-92, 0}, extent = {{-16, -16}, {16, 16}})));
    Modelica.Mechanics.Rotational.Sources.ConstantTorque brush(tau_constant = -K*I0) "空転の損失" annotation(Placement(transformation(origin = {-102, -48}, extent = {{-13, -13}, {13, 13}})));
    Modelica.Mechanics.Rotational.Components.LossyGear counter(ratio = 4, lossTable = [0, 0.8, 0.8, 0, 0]) "カウンターギヤと平ギヤ" annotation(Placement(transformation(origin = {-38, 0}, extent = {{-18, -18}, {18, 18}})));
    Modelica.Mechanics.Rotational.Components.IdealGear crownR(ratio = 1) "後ろのクラウンギヤ" annotation(Placement(transformation(origin = {44, 0}, extent = {{-15, -15}, {15, 15}})));
    Modelica.Mechanics.Rotational.Components.Inertia propeller(J = 1e-9) "プロペラシャフト" annotation(Placement(transformation(origin = {84, 0}, extent = {{-15, -15}, {15, 15}})));
    Modelica.Mechanics.Rotational.Components.IdealGear crownF(ratio = 1) "前のクラウンギヤ" annotation(Placement(transformation(origin = {124, 0}, extent = {{-15, -15}, {15, 15}})));
    Tire tireRL(side = -1, lon = -1) "左後ろ" annotation(Placement(transformation(origin = {40, 72}, extent = {{-20, -20}, {20, 20}})));
    Tire tireRR(side = 1, lon = -1) "右後ろ" annotation(Placement(transformation(origin = {40, -72}, extent = {{-20, -20}, {20, 20}})));
    Tire tireFL(side = -1, lon = 1) "左前" annotation(Placement(transformation(origin = {184, 72}, extent = {{-20, -20}, {20, 20}})));
    Tire tireFR(side = 1, lon = 1) "右前" annotation(Placement(transformation(origin = {184, -72}, extent = {{-20, -20}, {20, 20}})));
    Modelica.Mechanics.Translational.Components.Mass car(m = 0.135, s(start = 0, fixed = true), v(start = 0.01, fixed = true)) "車体125 g＋タイヤの回転分10 g" annotation(Placement(transformation(origin = {254, 0}, extent = {{-16, -16}, {16, 16}})));
    Modelica.Mechanics.Translational.Sources.QuadraticSpeedDependentForce air(f_nominal = -0.5*1.2*0.00263*25, ForceDirection = false, v_nominal = 5) "空気抵抗（OpenFOAM の結果）" annotation(Placement(transformation(origin = {318, 58}, extent = {{15, -15}, {-15, 15}})));
    Modelica.Mechanics.Translational.Sources.ConstantForce rolling(f_constant = -0.03*0.125*9.81) "転がり抵抗" annotation(Placement(transformation(origin = {318, 0}, extent = {{15, -15}, {-15, 15}})));
    inner CourseResistance course(mu = 0) "ローラーの抵抗。タイヤのすべりは各タイヤで計算する" annotation(Placement(transformation(origin = {318, -60}, extent = {{-16, -16}, {16, 16}})));
  equation
    connect(battery.p, Rb.p) annotation(Line(points = {{-222, 16}, {-222, 52}, {-211, 52}}, color = {0, 0, 255}));
    connect(Rb.n, Rm.p) annotation(Line(points = {{-181, 52}, {-165, 52}}, color = {0, 0, 255}));
    connect(Rm.n, emf.p) annotation(Line(points = {{-135, 52}, {-135, 16}}, color = {0, 0, 255}));
    connect(emf.n, battery.n) annotation(Line(points = {{-135, -16}, {-135, -28}, {-222, -28}, {-222, -16}}, color = {0, 0, 255}));
    connect(battery.n, ground.p) annotation(Line(points = {{-222, -16}, {-222, -47}}, color = {0, 0, 255}));
    connect(emf.flange, rotor.flange_a) annotation(Line(points = {{-119, 0}, {-108, 0}}, color = {0, 0, 0}));
    connect(brush.flange, rotor.flange_b) annotation(Line(points = {{-89, -48}, {-68, -48}, {-68, 0}, {-76, 0}}, color = {0, 0, 0}));
    connect(rotor.flange_b, counter.flange_a) annotation(Line(points = {{-76, 0}, {-56, 0}}, color = {0, 0, 0}));
    connect(counter.flange_b, tireRL.axle) annotation(Line(points = {{-20, 0}, {0, 0}, {0, 72}, {20, 72}}, color = {0, 0, 0}));
    connect(counter.flange_b, tireRR.axle) annotation(Line(points = {{-20, 0}, {0, 0}, {0, -72}, {20, -72}}, color = {0, 0, 0}));
    connect(counter.flange_b, crownR.flange_a) annotation(Line(points = {{-20, 0}, {29, 0}}, color = {0, 0, 0}));
    connect(crownR.flange_b, propeller.flange_a) annotation(Line(points = {{59, 0}, {69, 0}}, color = {0, 0, 0}));
    connect(propeller.flange_b, crownF.flange_a) annotation(Line(points = {{99, 0}, {109, 0}}, color = {0, 0, 0}));
    connect(crownF.flange_b, tireFL.axle) annotation(Line(points = {{139, 0}, {150, 0}, {150, 72}, {164, 72}}, color = {0, 0, 0}));
    connect(crownF.flange_b, tireFR.axle) annotation(Line(points = {{139, 0}, {150, 0}, {150, -72}, {164, -72}}, color = {0, 0, 0}));
    connect(tireRL.body, car.flange_a) annotation(Line(points = {{60, 72}, {72, 72}, {72, 102}, {222, 102}, {222, 0}, {238, 0}}, color = {0, 127, 0}));
    connect(tireFL.body, car.flange_a) annotation(Line(points = {{204, 72}, {222, 72}, {222, 0}, {238, 0}}, color = {0, 127, 0}));
    connect(tireRR.body, car.flange_a) annotation(Line(points = {{60, -72}, {72, -72}, {72, -106}, {222, -106}, {222, 0}, {238, 0}}, color = {0, 127, 0}));
    connect(tireFR.body, car.flange_a) annotation(Line(points = {{204, -72}, {222, -72}, {222, 0}, {238, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, rolling.flange) annotation(Line(points = {{270, 0}, {303, 0}}, color = {0, 127, 0}));
    connect(car.flange_b, air.flange) annotation(Line(points = {{270, 0}, {288, 0}, {288, 58}, {303, 58}}, color = {0, 127, 0}));
    connect(car.flange_b, course.flange) annotation(Line(points = {{270, 0}, {288, 0}, {288, -60}, {302, -60}}, color = {0, 127, 0}));
    annotation(experiment(StartTime = 0, StopTime = 16, Tolerance = 1e-7, Interval = 0.01),
      Diagram(coordinateSystem(extent = {{-250, -130}, {352, 130}}), graphics = {
        Rectangle(extent = {{-244, 96}, {-172, -100}}, lineColor = {25, 118, 210}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{-278.0, 125}, {-138.0, 111}}, textColor = {25, 118, 210}, textString = "①電池", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{-168, 96}, {-62, -100}}, lineColor = {198, 40, 40}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{-185.0, 125}, {-45.0, 111}}, textColor = {198, 40, 40}, textString = "②モーター", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{-58, 96}, {-16, -100}}, lineColor = {120, 80, 20}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{-107.0, 125}, {33.0, 111}}, textColor = {120, 80, 20}, textString = "③ギヤ", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{-10, 96}, {62, -100}}, lineColor = {60, 60, 60}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{-42.0, 125}, {98.0, 111}}, textColor = {60, 60, 60}, textString = "④後ろの車軸", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{65, 34}, {142, -34}}, lineColor = {180, 90, 0}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{34.0, 55}, {174.0, 41}}, textColor = {180, 90, 0}, textString = "⑤プロペラシャフト", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{145, 96}, {212, -100}}, lineColor = {60, 60, 60}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{106.0, 125}, {246.0, 111}}, textColor = {60, 60, 60}, textString = "⑥前の車軸", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{232, 96}, {276, -100}}, lineColor = {0, 121, 107}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{184.0, 125}, {324.0, 111}}, textColor = {0, 121, 107}, textString = "⑦車体", textStyle = {TextStyle.Bold}),
        Rectangle(extent = {{280, 96}, {346, -100}}, lineColor = {123, 31, 162}, pattern = LinePattern.Dash, lineThickness = 0.6),
        Text(extent = {{243.0, 125}, {383.0, 111}}, textColor = {123, 31, 162}, textString = "⑧抵抗", textStyle = {TextStyle.Bold}),
        Text(extent = {{2, 45}, {82, 35}}, textColor = {60, 60, 60}, textString = "左後ろ", textStyle = {TextStyle.Bold}),
        Text(extent = {{2, -36}, {82, -46}}, textColor = {60, 60, 60}, textString = "右後ろ", textStyle = {TextStyle.Bold}),
        Text(extent = {{146, 45}, {226, 35}}, textColor = {60, 60, 60}, textString = "左前", textStyle = {TextStyle.Bold}),
        Text(extent = {{146, -36}, {226, -46}}, textColor = {60, 60, 60}, textString = "右前", textStyle = {TextStyle.Bold}),
        Text(extent = {{-78, 39}, {2, 29}}, textColor = {120, 80, 20}, textString = "4:1", textStyle = {TextStyle.Bold}),
        Text(extent = {{278, 91}, {358, 81}}, textColor = {123, 31, 162}, textString = "空気", textStyle = {TextStyle.Bold}),
        Text(extent = {{278, 34}, {358, 24}}, textColor = {123, 31, 162}, textString = "転がり", textStyle = {TextStyle.Bold}),
        Text(extent = {{278, -27}, {358, -37}}, textColor = {123, 31, 162}, textString = "ローラー", textStyle = {TextStyle.Bold}),
        Text(extent = {{214, 35}, {294, 25}}, textColor = {0, 121, 107}, textString = "125 g", textStyle = {TextStyle.Bold})}));
  end Lap4WD;
  annotation(uses(Modelica(version = "4.1.0")));
  model Road "坂とジャンプ台の形。距離 → 高さと傾きの表を作る"
    parameter Modelica.Units.SI.Length x1 = 3 "坂の始まり" annotation(Dialog(group = "坂")); parameter Modelica.Units.SI.Length L1 = 3 "坂の長さ" annotation(Dialog(group = "坂")); parameter Modelica.Units.SI.Length H1 = 0.10 "坂の高さ（0なら平ら）" annotation(Dialog(group = "坂"));
    parameter Modelica.Units.SI.Length x2 = 8 "台の始まり" annotation(Dialog(group = "ジャンプ台")); parameter Modelica.Units.SI.Length L2 = 0.7 "上りの長さ" annotation(Dialog(group = "ジャンプ台")); parameter Modelica.Units.SI.Length H2 = 0.10 "台の高さ（0なら平ら）" annotation(Dialog(group = "ジャンプ台")); parameter Modelica.Units.SI.Length Ld = 0.1 "裏側の下りの長さ" annotation(Dialog(group = "ジャンプ台")); parameter Modelica.Units.SI.Length wi = 0.04 "入口の丸め（半径で約1.1 m）" annotation(Dialog(group = "ジャンプ台")); parameter Modelica.Units.SI.Length w = 0.012 "先の角の丸め" annotation(Dialog(group = "ジャンプ台"));
    parameter Modelica.Units.SI.Length wall = 0.0575 "車線の中央から壁まで" annotation(Dialog(group = "壁")); parameter Modelica.Units.SI.Length hw = 0.05 "壁の高さ" annotation(Dialog(group = "壁"));
    final parameter Real grid[194] = cat(1, {-10.0}, linspace(x1 - 0.1, x1 + L1 + 0.1, 65), linspace(x2 - 0.4, x2 + L2 - 0.1, 51), linspace(x2 + L2 - 0.096, x2 + L2 + Ld + 0.1, 75), {x2 + L2 + Ld + 0.4, 100.0});
    final parameter Real table[194, 3] = shape(grid, x1, L1, H1, x2, L2, H2, Ld, wi, w) "距離、高さ、傾き";
    function shape "コースの形の式"
      input Real x[:], x1, L1, H1, x2, L2, H2, Ld, wi, w; output Real t[size(x, 1), 3];
    protected Real k1 = H2/L2, k2 = H2/Ld; Boolean on;
      function sp input Real a; output Real y; algorithm y := if a > 30 then a elseif a < -30 then 0 else log(1 + exp(a)); end sp;
      function sg input Real a; output Real y; algorithm y := if a > 30 then 1 elseif a < -30 then 0 else 1/(1 + exp(-a)); end sg;
    algorithm
      for i in 1:size(x, 1) loop
        on := x[i] > x1 and x[i] < x1 + L1;
        t[i, :] := {x[i], (if on then H1/2*(1 - cos(2*Modelica.Constants.pi*(x[i] - x1)/L1)) else 0) + wi*k1*sp((x[i] - x2)/wi) - w*((k1 + k2)*sp((x[i] - x2 - L2)/w) - k2*sp((x[i] - x2 - L2 - Ld)/w)),
          (if on then H1*Modelica.Constants.pi/L1*sin(2*Modelica.Constants.pi*(x[i] - x1)/L1) else 0) + k1*sg((x[i] - x2)/wi) - (k1 + k2)*sg((x[i] - x2 - L2)/w) + k2*sg((x[i] - x2 - L2 - Ld)/w)};
      end for;
    end shape;
    annotation(defaultComponentPrefixes = "inner", Icon(graphics = {Polygon(points = {{-100, -40}, {-70, -40}, {-40, 0}, {-10, -40}, {20, -40}, {70, 20}, {76, -40}, {100, -40}, {100, -60}, {-100, -60}}, lineColor = {90, 100, 115}, fillColor = {159, 179, 200}, fillPattern = FillPattern.Solid), Text(extent = {{-100, 80}, {100, 40}}, textColor = {0, 0, 255}, textString = "%name")}));
  end Road;

  model Contact "車体の1点（タイヤ、バンパーなど）と、路面・壁との接触。センサーと力の部品は標準ライブラリ。接触の式だけを埋め込む"
    Modelica.Mechanics.MultiBody.Interfaces.Frame_a frame_a "車体の点（タイヤなら車軸の中心）" annotation(Placement(transformation(extent = {{-116, -16}, {-84, 16}})));
    outer Road road; outer Real omega "タイヤの回転の速さ";
    parameter Boolean wheel = false "タイヤなら true"; parameter Modelica.Units.SI.Length r = 0 "半径"; parameter Real k(unit = "N/m") = 2000 "ばね"; parameter Real c(unit = "N.s/m") = 2.5 "減衰"; parameter Real mu = 0.2 "摩擦係数"; parameter Real s0 = 0.05 "摩擦力が立ち上がるすべり率"; parameter Real Crr = 0 "転がり抵抗の係数";
    Modelica.Mechanics.MultiBody.Sensors.AbsolutePosition pos(resolveInFrame = Modelica.Mechanics.MultiBody.Types.ResolveInFrameA.world) "位置" annotation(Placement(transformation(origin = {-50, 70}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Sensors.AbsoluteVelocity vel(resolveInFrame = Modelica.Mechanics.MultiBody.Types.ResolveInFrameA.world) "速度" annotation(Placement(transformation(origin = {-50, 40}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Sensors.AbsoluteAngularVelocity ang(resolveInFrame = Modelica.Mechanics.MultiBody.Types.ResolveInFrameA.world) "角速度" annotation(Placement(transformation(origin = {-50, 10}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Sensors.TransformAbsoluteVector ahead(frame_r_in = Modelica.Mechanics.MultiBody.Types.ResolveInFrameA.frame_a, frame_r_out = Modelica.Mechanics.MultiBody.Types.ResolveInFrameA.world) "車体の前の向き" annotation(Placement(transformation(origin = {-50, -25}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Blocks.Sources.Constant ex[3](k = {1, 0, 0}) annotation(Placement(transformation(origin = {-80, -60}, extent = {{-7, -7}, {7, 7}}, rotation = 0)));
    Modelica.Blocks.Tables.CombiTable1Ds height(table = road.table, columns = {2, 3}, smoothness = Modelica.Blocks.Types.Smoothness.ContinuousDerivative) "距離 → 路面の高さと傾き" annotation(Placement(transformation(origin = {0, 76}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Forces.WorldForceAndTorque push(animation = false) "車体を押す力とトルク" annotation(Placement(transformation(origin = {70, 0}, extent = {{-12, -12}, {12, 12}}, rotation = 0)));
    Modelica.Units.SI.Force N "荷重（離れていれば0）", Fx "前へ押す力", Fy "横の力", Nw "壁が押す力"; Modelica.Units.SI.Length d "つぶれ";
  protected
    Real n[3] "路面に直角な向き", rc[3], e[3], l[3], vc[3], sx, sy, sa, F, vf;
  equation
    connect(frame_a, pos.frame_a) annotation(Line(points = {{-100, 0}, {-72, 0}, {-72, 70}, {-60, 70}}, color = {95, 95, 95})); connect(frame_a, vel.frame_a) annotation(Line(points = {{-100, 0}, {-72, 0}, {-72, 40}, {-60, 40}}, color = {95, 95, 95})); connect(frame_a, ang.frame_a) annotation(Line(points = {{-100, 0}, {-72, 0}, {-72, 10}, {-60, 10}}, color = {95, 95, 95})); connect(frame_a, ahead.frame_a) annotation(Line(points = {{-100, 0}, {-72, 0}, {-72, -25}, {-60, -25}}, color = {95, 95, 95}));
    connect(ex.y, ahead.r_in) annotation(Line(points = {{-72.3, -60}, {-50, -60}, {-50, -37}}, color = {0, 0, 127})); connect(pos.r[1], height.u) annotation(Line(points = {{-39, 70}, {-26, 70}, {-26, 76}, {-12, 76}}, color = {0, 0, 127})); connect(push.frame_b, frame_a) annotation(Line(points = {{82, 0}, {92, 0}, {92, -90}, {-100, -90}, {-100, 0}}, color = {95, 95, 95}));
    // ここから下が、標準ライブラリにない接触の式
    n = {-height.y[2], 0, 1}/sqrt(1 + height.y[2]^2); rc = -r*n; d = r - (pos.r[3] - height.y[1])*n[3];
    N = noEvent(if d > 0 and d < 0.03 then max(0, k*d - c*(vel.v*n)) else 0) "ばね＋減衰。離れていれば0";
    e = (ahead.r_out - (ahead.r_out*n)*n)/sqrt(1e-6 + 1 - (ahead.r_out*n)^2); l = cross(n, e); vf = vel.v*e; vc = vel.v + cross(ang.w, rc);
    sx = (if wheel then omega*r else 0) - vc*e; sy = -(vc*l); sa = sqrt(sx^2 + sy^2 + 1e-10);
    F = mu*N*tanh(sa/(s0*sqrt(vf^2 + 0.01))); Fx = F*sx/sa; Fy = F*sy/sa;
    Nw = noEvent(if pos.r[3] < height.y[1] + road.hw and pos.r[3] > height.y[1] - 0.01 then (if pos.r[2] > road.wall and pos.r[2] < road.wall + 0.012 then -max(0, 1000*(pos.r[2] - road.wall) + vel.v[2]) elseif pos.r[2] < -road.wall and pos.r[2] > -road.wall - 0.012 then max(0, 1000*(-road.wall - pos.r[2]) - vel.v[2]) else 0) else 0);
    push.force = N*n + (Fx - Crr*N*tanh(vf/0.01))*e + Fy*l + {-0.03*abs(Nw)*tanh(vel.v[1]/0.01), Nw, 0}; push.torque = cross(rc, N*n + Fx*e + Fy*l);
    annotation(Icon(graphics = {Ellipse(extent = {{-50, 70}, {50, -30}}, fillColor = {60, 60, 60}, fillPattern = FillPattern.Solid), Line(points = {{-90, -30}, {90, -30}}, thickness = 1), Line(points = {{0, -90}, {0, -34}}, color = {21, 101, 192}, thickness = 1, arrow = {Arrow.None, Arrow.Filled}), Text(extent = {{-100, 110}, {100, 75}}, textColor = {0, 0, 255}, textString = "%name")}), Diagram(graphics = {Rectangle(extent = {{-30, 50}, {48, -50}}, lineColor = {198, 40, 40}, lineThickness = 0.5), Text(extent = {{-28, 34}, {46, 10}}, textColor = {198, 40, 40}, textString = "接触の式"), Text(extent = {{-28, -4}, {46, -28}}, textColor = {198, 40, 40}, textString = "（埋め込み）")}));
  end Contact;

  model CarBody "車体。前後・左右・上下と3つの傾きを動かす（MultiBodyの部品をまとめたもの）"
    Modelica.Mechanics.Rotational.Interfaces.Flange_a axle "車軸（4輪は軸でつながり、同じ回転数）" annotation(Placement(transformation(extent = {{-110, 50}, {-90, 70}})));
    Modelica.Mechanics.MultiBody.Interfaces.Frame_b frame "モーターなどを載せる所（重心）" annotation(Placement(transformation(extent = {{84, -16}, {116, 16}})));
    parameter Real front = 0.4 "止まっているとき、前の2輪にかかる荷重の割合（仮）" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.Mass m = 0.125 "車の重さ" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.Length h = 0.020 "重心の高さ（仮）" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.Length wb = 0.080 "車軸の間隔" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.Length tr = 0.075 "左右のタイヤの間隔" annotation(Dialog(group = "車体"));
    parameter Modelica.Units.SI.MomentOfInertia Ix = 1.0e-4 "左右の傾きの慣性（90×40 mmの箱として見積もり）" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.MomentOfInertia Iy = 2.7e-4 "前後の傾きの慣性（155×40 mmの箱として見積もり）" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.MomentOfInertia Iz = 3.3e-4 "向きの変化の慣性（155×90 mmの箱として見積もり）" annotation(Dialog(group = "車体"));
    parameter Modelica.Units.SI.Length Lb = 0.070 "車の中央からバンパーの先まで（仮）" annotation(Dialog(group = "車体")); parameter Modelica.Units.SI.Length hb = 0.008 "バンパーの下の高さ（仮）" annotation(Dialog(group = "車体")); parameter Real CdA = 0.00263 "空気抵抗：抗力係数×面積 [m2]（OpenFOAMの結果）" annotation(Dialog(group = "車体"));
    parameter Modelica.Units.SI.Radius r = 0.015 "タイヤの半径" annotation(Dialog(group = "タイヤ")); parameter Real kt(unit = "N/m") = 2000 "タイヤのばね（1輪分、仮）" annotation(Dialog(group = "タイヤ")); parameter Real ct(unit = "N.s/m") = 2.5 "タイヤの減衰（1輪分、仮）" annotation(Dialog(group = "タイヤ")); parameter Real mu = 0.5 "タイヤの摩擦係数（仮）" annotation(Dialog(group = "タイヤ")); parameter Real Crr = 0.03 "転がり抵抗の係数（仮）" annotation(Dialog(group = "タイヤ")); parameter Real mub = 0.2 "バンパー・車体の摩擦係数（仮）" annotation(Dialog(group = "タイヤ")); parameter Modelica.Units.SI.MomentOfInertia Jw = 2.25e-6 "タイヤ4本の回転の慣性（重さに直して10 g）" annotation(Dialog(group = "タイヤ"));
    Modelica.Mechanics.MultiBody.Parts.Fixed origin(animation = false) "地面に固定した原点" annotation(Placement(transformation(origin = {-84, -46}, extent = {{-9, -9}, {9, 9}})));
    Modelica.Mechanics.MultiBody.Joints.Prismatic moveX(n = {1, 0, 0}, s(start = 0, fixed = true), v(start = 0.01, fixed = true), animation = false) "前後の動き" annotation(Placement(transformation(origin = {-80, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Prismatic moveY(n = {0, 1, 0}, s(start = 0, fixed = true), v(start = 0, fixed = true), animation = false) "左右の動き" annotation(Placement(transformation(origin = {-54, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Prismatic moveZ(n = {0, 0, 1}, s(start = h - 0.00015, fixed = true), v(start = 0, fixed = true), animation = false) "上下の動き" annotation(Placement(transformation(origin = {-28, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Revolute yaw(n = {0, 0, 1}, phi(start = 0, fixed = true), w(start = 0, fixed = true), animation = false) "向き" annotation(Placement(transformation(origin = {-2, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Revolute pitch(n = {0, -1, 0}, phi(start = 0, fixed = true), w(start = 0, fixed = true), animation = false) "前後の傾き（前が上がると＋）" annotation(Placement(transformation(origin = {24, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Joints.Revolute roll(n = {1, 0, 0}, phi(start = 0, fixed = true), w(start = 0, fixed = true), animation = false) "左右の傾き" annotation(Placement(transformation(origin = {50, -80}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Parts.Body body(r_CM = {0, 0, 0}, m = m, I_11 = Ix, I_22 = Iy, I_33 = Iz, animation = false) "車体の重さと慣性" annotation(Placement(transformation(origin = {84, -50}, extent = {{-9, -9}, {9, 9}}, rotation = 90)));
    Modelica.Mechanics.MultiBody.Parts.Rotor1D wheels(J = Jw, n = {0, 1, 0}, animation = false) "タイヤ4本の回転" annotation(Placement(transformation(origin = {-30, 60}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.Rotational.Sources.Torque road_to_axle "路面からタイヤへのトルク" annotation(Placement(transformation(origin = {10, 60}, extent = {{-9, -9}, {9, 9}}, rotation = 180)));
    Modelica.Mechanics.MultiBody.Forces.WorldForce air(animation = false) "空気抵抗" annotation(Placement(transformation(origin = {50, 84}, extent = {{-8, -8}, {8, 8}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Parts.FixedTranslation armT[4](r = {{(1 - front)*wb, tr/2, r - h}, {(1 - front)*wb, -tr/2, r - h}, {-front*wb, tr/2, r - h}, {-front*wb, -tr/2, r - h}}, each animation = false) "タイヤの位置（左前、右前、左後、右後）" annotation(Placement(transformation(origin = {20, 20}, extent = {{-9, -9}, {9, 9}}, rotation = 180)));
    Contact tire[4](each wheel = true, each r = r, each k = kt, each c = ct, each mu = mu, each Crr = Crr) "タイヤと路面の接触" annotation(Placement(transformation(origin = {-20, 20}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
    Modelica.Mechanics.MultiBody.Parts.FixedTranslation armB[8](r = {{(0.5 - front)*wb + Lb, 0.0525, hb - h}, {(0.5 - front)*wb + Lb, -0.0525, hb - h}, {(0.5 - front)*wb - Lb, 0.0525, hb - h}, {(0.5 - front)*wb - Lb, -0.0525, hb - h}, {(0.5 - front)*wb - 0.05, 0.03, 0.024}, {(0.5 - front)*wb - 0.05, -0.03, 0.024}, {(0.5 - front)*wb + 0.01, 0.01, 0.02}, {(0.5 - front)*wb + 0.01, -0.01, 0.02}}, each animation = false) "バンパーの角4、ウイング2、屋根2の位置" annotation(Placement(transformation(origin = {20, -30}, extent = {{-9, -9}, {9, 9}}, rotation = 180)));
    Contact part[8](each mu = mub) "車体と路面・壁の接触" annotation(Placement(transformation(origin = {-20, -30}, extent = {{-10, -10}, {10, 10}}, rotation = 180)));
    inner Real omega = wheels.w "タイヤの回転の速さ";
    Modelica.Units.SI.Position x = moveX.s "重心の位置", y = moveY.s, z = moveZ.s "重心の高さ"; Modelica.Units.SI.Velocity v = moveX.v "進む速さ", vz = moveZ.v; Modelica.Units.SI.Angle th = pitch.phi "車体の傾き（前が上がると＋）";
    Modelica.Units.SI.Force N[4] = {tire[1].N + tire[2].N, tire[3].N + tire[4].N, part[1].N + part[2].N, part[3].N + part[4].N} "荷重：前の2輪、後ろの2輪、前のバンパー、後ろのバンパー"; Modelica.Units.SI.Force F[2] = {tire[1].Fx + tire[2].Fx, tire[3].Fx + tire[4].Fx} "前へ押す力：前の2輪、後ろの2輪";
  equation
    connect(origin.frame_b, moveX.frame_a) annotation(Line(points = {{-75, -46}, {-70, -46}, {-70, -64}, {-94, -64}, {-94, -80}, {-88, -80}}, color = {95, 95, 95}));
    connect(moveX.frame_b, moveY.frame_a) annotation(Line(points = {{-72, -80}, {-62, -80}}, color = {95, 95, 95}));
    connect(moveY.frame_b, moveZ.frame_a) annotation(Line(points = {{-46, -80}, {-36, -80}}, color = {95, 95, 95}));
    connect(moveZ.frame_b, yaw.frame_a) annotation(Line(points = {{-20, -80}, {-10, -80}}, color = {95, 95, 95}));
    connect(yaw.frame_b, pitch.frame_a) annotation(Line(points = {{6, -80}, {16, -80}}, color = {95, 95, 95}));
    connect(pitch.frame_b, roll.frame_a) annotation(Line(points = {{32, -80}, {42, -80}}, color = {95, 95, 95}));
    connect(roll.frame_b, frame) annotation(Line(points = {{58, -80}, {66, -80}, {66, 0}, {100, 0}}, color = {95, 95, 95}));
    connect(body.frame_a, frame) annotation(Line(points = {{84, -59}, {84, -66}, {66, -66}, {66, 0}, {100, 0}}, color = {95, 95, 95}));
    connect(wheels.frame_a, frame) annotation(Line(points = {{-30, 50}, {-30, 42}, {66, 42}, {66, 0}, {100, 0}}, color = {95, 95, 95}));
    connect(air.frame_b, frame) annotation(Line(points = {{58, 84}, {66, 84}, {66, 0}, {100, 0}}, color = {95, 95, 95}));
    connect(axle, wheels.flange_a) annotation(Line(points = {{-100, 60}, {-40, 60}}, color = {0, 0, 0}));
    connect(wheels.flange_b, road_to_axle.flange) annotation(Line(points = {{-20, 60}, {1, 60}}, color = {0, 0, 0}));
    for i in 1:4 loop
      connect(frame, armT[i].frame_a);
    end for;
    connect(armT.frame_b, tire.frame_a) annotation(Line(points = {{11, 20}, {-10, 20}}, color = {95, 95, 95}));
    for i in 1:8 loop
      connect(frame, armB[i].frame_a);
    end for;
    connect(armB.frame_b, part.frame_a) annotation(Line(points = {{11, -30}, {-10, -30}}, color = {95, 95, 95}));
    road_to_axle.tau = -r*sum(tire.Fx);
    air.force = -0.5*1.2*CdA*sqrt(moveX.v^2 + moveY.v^2 + moveZ.v^2)*{moveX.v, moveY.v, moveZ.v};
    annotation(Icon(graphics = {Polygon(points = {{-80, -30}, {-80, 0}, {-30, 4}, {-5, 30}, {30, 28}, {45, 2}, {85, -10}, {85, -30}}, lineColor = {0, 121, 107}, fillColor = {190, 225, 218}, fillPattern = FillPattern.Solid), Ellipse(extent = {{-72, -14}, {-32, -54}}, fillColor = {60, 60, 60}, fillPattern = FillPattern.Solid), Ellipse(extent = {{26, -10}, {66, -50}}, fillColor = {60, 60, 60}, fillPattern = FillPattern.Solid), Line(points = {{-100, 60}, {-52, 60}, {-52, -30}}, color = {0, 0, 0}), Text(extent = {{-100, 110}, {100, 75}}, textColor = {0, 0, 255}, textString = "%name")}), Diagram(graphics = {Line(points = {{29, 20}, {66, 20}}, color = {95, 95, 95}), Line(points = {{29, -30}, {66, -30}}, color = {95, 95, 95})}));
  end CarBody;

  model JumpTrack "坂とジャンプ台のある直線コース（電池・モーター・ギヤは Lap と同じ。車体は MultiBody）"
    extends Modelica.Icons.Example;
    parameter Real K(unit = "N.m/A") = 1.17579e-3 "モーターの定数（トルクチューン2）";
    parameter Real I0(unit = "A") = 0.43 "空転の電流";
    Modelica.Electrical.Analog.Sources.ConstantVoltage battery(V = 2.6) "電池2本" annotation(Placement(transformation(origin = {-90, 0}, extent = {{-10, 10}, {10, -10}}, rotation = -90)));
    Modelica.Electrical.Analog.Basic.Resistor Rb(R = 0.10) "電池と接点の抵抗" annotation(Placement(transformation(origin = {-70, 30}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Electrical.Analog.Basic.Ground ground annotation(Placement(transformation(origin = {-90, -50}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Electrical.Analog.Basic.Resistor Rm(R = 3/6.7) "モーターの抵抗" annotation(Placement(transformation(origin = {-40, 30}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Electrical.Analog.Basic.RotationalEMF emf(k = K) "電流とトルクの変換" annotation(Placement(transformation(origin = {-20, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.MultiBody.Parts.Rotor1D rotor(J = 1.5e-7, n = {0, 1, 0}, animation = false) "回転子（車体に載る）" annotation(Placement(transformation(origin = {10, 0}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.Rotational.Sources.ConstantTorque brush(tau_constant = -K*I0) "空転の損失" annotation(Placement(transformation(origin = {10, -40}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Mechanics.Rotational.Components.LossyGear gear(ratio = 4, lossTable = [0, 0.8, 0.8, 0, 0]) "ギヤ比4、効率0.8" annotation(Placement(transformation(origin = {45, 0}, extent = {{-10, -10}, {10, 10}})));
    CarBody car "車体" annotation(Placement(transformation(origin = {88, -7}, extent = {{-18, -18}, {18, 18}})));
    inner Road road "坂とジャンプ台の形" annotation(Placement(transformation(origin = {88, -48}, extent = {{-14, -14}, {14, 14}})));
    inner Modelica.Mechanics.MultiBody.World world(n = {0, 0, -1}, enableAnimation = false) "重力" annotation(Placement(transformation(origin = {44, -50}, extent = {{-9, -9}, {9, 9}})));
  equation
    connect(battery.p, Rb.p) annotation(Line(points = {{-90, 10}, {-90, 30}, {-80, 30}}, color = {0, 0, 255}));
    connect(Rb.n, Rm.p) annotation(Line(points = {{-60, 30}, {-50, 30}}, color = {0, 0, 255}));
    connect(Rm.n, emf.p) annotation(Line(points = {{-30, 30}, {-20, 30}, {-20, 10}}, color = {0, 0, 255}));
    connect(emf.n, battery.n) annotation(Line(points = {{-20, -10}, {-20, -30}, {-90, -30}, {-90, -10}}, color = {0, 0, 255}));
    connect(battery.n, ground.p) annotation(Line(points = {{-90, -10}, {-90, -40}}, color = {0, 0, 255}));
    connect(emf.flange, rotor.flange_a) annotation(Line(points = {{-10, 0}, {0, 0}}));
    connect(brush.flange, rotor.flange_b) annotation(Line(points = {{20, -40}, {24, -40}, {24, 0}, {20, 0}}));
    connect(rotor.flange_b, gear.flange_a) annotation(Line(points = {{20, 0}, {35, 0}}));
    connect(gear.flange_b, car.axle) annotation(Line(points = {{55, 0}, {62, 0}, {62, 3.8}, {70, 3.8}}));
    connect(rotor.frame_a, car.frame) annotation(Line(points = {{10, -10}, {10, -22}, {34, -22}, {34, -32}, {110, -32}, {110, -7}, {106, -7}}, color = {95, 95, 95}));
    annotation(experiment(StartTime = 0, StopTime = 3.5, Tolerance = 1e-7, Interval = 0.0005), Diagram(coordinateSystem(extent = {{-110, -80}, {120, 85}}), graphics = {Rectangle(extent = {{-106, 62}, {-57, -66}}, lineColor = {25, 118, 210}, pattern = LinePattern.Dash, lineThickness = 0.5), Text(extent = {{-121.5, 78}, {-41.5, 65}}, textColor = {25, 118, 210}, textString = "①電池", textStyle = {TextStyle.Bold}), Rectangle(extent = {{-54, 62}, {29, -66}}, lineColor = {198, 40, 40}, pattern = LinePattern.Dash, lineThickness = 0.5), Text(extent = {{-52.5, 78}, {27.5, 65}}, textColor = {198, 40, 40}, textString = "②モーター", textStyle = {TextStyle.Bold}), Rectangle(extent = {{32, 62}, {58, -66}}, lineColor = {120, 80, 20}, pattern = LinePattern.Dash, lineThickness = 0.5), Text(extent = {{5.0, 78}, {85.0, 65}}, textColor = {120, 80, 20}, textString = "③ギヤ", textStyle = {TextStyle.Bold}), Rectangle(extent = {{61, 62}, {116, -66}}, lineColor = {0, 121, 107}, pattern = LinePattern.Dash, lineThickness = 0.5), Text(extent = {{48.5, 78}, {128.5, 65}}, textColor = {0, 121, 107}, textString = "④車体", textStyle = {TextStyle.Bold})}));
  end JumpTrack;

  model Tornado "マグナムトルネード。JumpTrack に、空中で車体をひねるトルクを足したもの"
    extends JumpTrack;
    parameter Real turns = 4 "空中で回る回数（0なら回らない）" annotation(Dialog(group = "ひねり")); parameter Boolean stop = true "着地の前に回転を止めるなら true" annotation(Dialog(group = "ひねり"));
    parameter Modelica.Units.SI.Time tOn = 2.230 "回し始める時刻（台を離れた直後）" annotation(Dialog(group = "ひねり")); parameter Modelica.Units.SI.Time tOff = 2.430 "止め始める時刻" annotation(Dialog(group = "ひねり")); parameter Modelica.Units.SI.Time dt = 0.020 "トルクをかける時間" annotation(Dialog(group = "ひねり"));
    final parameter Modelica.Units.SI.AngularVelocity spin = 2*Modelica.Constants.pi*turns/(tOff - tOn) "回転の速さ";
    Modelica.Blocks.Sources.RealExpression twist[3](y = {car.Ix*spin*Modelica.Constants.pi/(2*dt)*(noEvent(if time > tOn and time < tOn + dt then sin(Modelica.Constants.pi*(time - tOn)/dt) else 0) - (if stop then 1 else 0)*noEvent(if time > tOff and time < tOff + dt then sin(Modelica.Constants.pi*(time - tOff)/dt) else 0)), 0, 0}) "ひねるトルク（外から与える）" annotation(Placement(transformation(origin = {76, 42}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
    Modelica.Mechanics.MultiBody.Forces.WorldTorque kick(resolveInFrame = Modelica.Mechanics.MultiBody.Types.ResolveInFrameB.frame_b, animation = false) "車体の前後軸まわりにひねる" annotation(Placement(transformation(origin = {104, 42}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  equation
    connect(twist.y, kick.torque) annotation(Line(points = {{87, 42}, {92, 42}}, color = {0, 0, 127}));
    connect(kick.frame_b, car.frame) annotation(Line(points = {{114, 42}, {116, 42}, {116, -7}, {106, -7}}, color = {95, 95, 95}));
    annotation(experiment(StartTime = 0, StopTime = 3.5, Tolerance = 1e-7, Interval = 0.0005));
  end Tornado;


end Mini4WD;
