package L10_Tornado "第10章：マグナムトルネード。計算するのは Tornado"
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
  annotation(uses(Modelica(version = "4.1.0")));
end L10_Tornado;
