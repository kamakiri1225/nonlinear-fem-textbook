model CupHotWater002
  extends Modelica.Icons.Example;
  import pi = Modelica.Constants.pi;
  parameter Real T_hot = 273.15 + 82 "A 注ぐお湯の温度 [K]" annotation(Dialog(tab="冷却実験", group="A 注湯"));
  //ambient
  parameter Real Tamb = 273.15 + 27.6 "外気温" annotation(Dialog(tab="冷却実験", group="D 室温"));
  //tub (桶) parameter : 底面 190×100 mm, 高さ 30 mm
  parameter Real W = 190/1000 "桶の幅(内寸)" annotation(Dialog(tab="冷却実験", group="C 桶の内寸"));
  parameter Real Dp = 100/1000 "桶の奥行き(内寸)" annotation(Dialog(tab="冷却実験", group="C 桶の内寸"));
  parameter Real L = 30/1000 "桶の高さ" annotation(Dialog(tab="冷却実験", group="C 桶の内寸"));
  parameter Real level_fill = 20/1000 "目標注湯水位" annotation(Dialog(tab="冷却実験", group="B 水位制御"));
  parameter Real cup_t = 0.5/1000 "桶側壁厚";
  parameter Real cup_t_bottom = 0.5/1000 "桶底厚";
  parameter Real crossArea_tub = W*Dp "桶断面積";
  parameter Real peri_in = 2*(W + Dp) "内周長";
  parameter Real peri_mid = 2*((W + cup_t) + (Dp + cup_t)) "壁中央周長";
  parameter Real peri_out = 2*((W + 2*cup_t) + (Dp + 2*cup_t)) "外周長";
  parameter Real V = ((W + 2*cup_t)*(Dp + 2*cup_t) - W*Dp)*L "桶側壁の材料体積";
  parameter Real Sin = peri_in*L "内側側壁面積";
  parameter Real Sout = peri_out*L "外側側壁面積";
  parameter Real A_top = W*Dp "液面(上面)面積";
  parameter Real A_bot_out = (W + 2*cup_t)*(Dp + 2*cup_t) "外底面積";
  parameter Real A_mid = peri_mid*L "壁中央での伝導面積";
  //cup materials (ステンレス SUS304)
  parameter Real rho = 7900 "SUS304 密度";
  parameter Real k = 16 "SUS304 熱伝導率" annotation(Dialog(tab="冷却実験", group="⑤ ステンレス"));
  parameter Real cp = 500 "SUS304 比熱";
  parameter Real h = 10 "桶側面・底-外気の熱伝達率" annotation(Dialog(tab="冷却実験", group="② 側面と③底面"));
  parameter Real h_top = 55 "液面(上面)の実効熱伝達率(蒸発含む)" annotation(Dialog(tab="冷却実験", group="① 水面"));
  //liquid parameter
  parameter Real h_l = 1000 "桶内固液熱伝達率" annotation(Dialog(tab="冷却実験", group="④ 内壁"));
  //yakan (注湯源) parameter
  parameter Real R_y = 50/1000 "やかん半径";
  parameter Real L_y = 120/1000 "やかん高さ";
  parameter Real level_start = 100/1000 "やかん初期水位";
  replaceable package Medium = Modelica.Media.Water.StandardWater;
  Modelica.Fluid.Vessels.OpenTank cup(redeclare package Medium = Medium, T_start = Tamb, crossArea = crossArea_tub, height = L, level_start = 0, nPorts = 1, portsData = {Modelica.Fluid.Vessels.BaseClasses.VesselPortsData(diameter = 15/1000, height = 0)}, use_HeatTransfer = true, use_portsData = true) annotation(
    Placement(visible = true, transformation(origin = {50, -30}, extent = {{-20, -20}, {20, 20}}, rotation = 0)));
  inner Modelica.Fluid.System system annotation(
    Placement(visible = true, transformation(origin = {100, 176}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.Convection convection1 annotation(
    Placement(visible = true, transformation(origin = {-52, 30}, extent = {{10, -10}, {-10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant const(k = h_top*A_top) annotation(
    Placement(visible = true, transformation(origin = {-54, 70}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor thermalConductor1(G = 2*k*A_mid/cup_t) annotation(
    Placement(visible = true, transformation(origin = {-42, -82}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.Convection convection2 annotation(
    Placement(visible = true, transformation(origin = {-142, -82}, extent = {{10, -10}, {-10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant const1(k = h*Sout) annotation(
    Placement(transformation(origin = {-142, -44}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature fixedTemperature2(T = Tamb) annotation(
    Placement(visible = true, transformation(origin = {-186, -8}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor thermalConductor2(G = 2*k*A_mid/cup_t) annotation(
    Placement(visible = true, transformation(origin = {-98, -82}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor heatCapacitor1(C = cp*V*rho, T(fixed = true, start = Tamb)) annotation(
    Placement(visible = true, transformation(origin = {-72, -48}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.Convection convection3 annotation(
    Placement(visible = true, transformation(origin = {-142, -126}, extent = {{10, 10}, {-10, -10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant const2(k = h*A_bot_out) annotation(
    Placement(visible = true, transformation(origin = {-144, -164}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Fluid.Vessels.OpenTank yakan(redeclare package Medium = Medium, T_start = T_hot, crossArea = R_y^2*pi, height = L_y, level_start = level_start, nPorts = 1, portsData = {Modelica.Fluid.Vessels.BaseClasses.VesselPortsData(diameter = 5/1000)}, use_HeatTransfer = true, use_portsData = true) annotation(
    Placement(visible = true, transformation(origin = {50, 162}, extent = {{-20, -20}, {20, 20}}, rotation = 0)));
  Modelica.Fluid.Pipes.StaticPipe pipe(redeclare package Medium = Medium, diameter = 15/1000, height_ab = -50/1000, length = 50/1000) annotation(
    Placement(visible = true, transformation(origin = {50, 92}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Fluid.Valves.ValveIncompressible valveIncompressible1(redeclare package Medium = Medium, dp_nominal = 100000, filteredOpening = true, leakageOpening = 1e-6, m_flow_nominal = 0.9) annotation(
    Placement(visible = true, transformation(origin = {50, 48}, extent = {{-10, -10}, {10, 10}}, rotation = -90)));
  Modelica.Blocks.Sources.Ramp ramp1(duration = 1, offset = 1e-6, startTime = 0) annotation(
    Placement(visible = true, transformation(origin = {166, 50}, extent = {{10, -10}, {-10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.CombiTimeTable combiTimeTable1(columns = 2:2, table = [0, 80.0; 60, 79.1; 120, 74.2; 180, 70.5; 240, 66.2; 300, 64.8; 360, 62.2; 420, 60.3; 480, 58.3; 540, 56.7; 600, 55.0; 660, 53.5; 720, 52.1; 780, 50.6; 840, 50.1; 900, 49.3; 960, 47.7; 1020, 46.9; 1080, 45.8; 1140, 45.0; 1200, 44.5; 1260, 43.7; 1500, 41.3; 1800, 38.7; 2100, 36.7; 2400, 35.2; 2700, 33.6; 3000, 32.8; 3300, 31.8; 3600, 31.0]) annotation(
    Placement(visible = true, transformation(origin = {176, -180}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant const3(k = 1) annotation(
    Placement(visible = true, transformation(origin = {168, 92}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Thermal.HeatTransfer.Components.Convection convection4 annotation(
    Placement(visible = true, transformation(origin = {-2, -84}, extent = {{-10, 10}, {10, -10}}, rotation = 0)));
  Modelica.Blocks.Sources.Constant const4(k = Sin*h_l) annotation(
    Placement(visible = true, transformation(origin = {-2, -120}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Blocks.Sources.Constant const5(k = 2*R_y*pi*L_y*h) annotation(
    Placement(visible = true, transformation(origin = {-8, 130}, extent = {{-10, -10}, {10, 10}}, rotation = 90)));
  Modelica.Thermal.HeatTransfer.Components.Convection convection5 annotation(
    Placement(visible = true, transformation(origin = {-8, 166}, extent = {{-10, 10}, {10, -10}}, rotation = 0)));
  Modelica.Blocks.Sources.RealExpression valveCmd(y = if cup.level < level_fill then 1 else 0) annotation(
    Placement(visible = true, transformation(origin = {90, 48}, extent = {{-10, -10}, {10, 10}}, rotation = 0)));
  Modelica.Blocks.Interfaces.RealOutput y_cup_fracLevel annotation(
    Placement(transformation(origin = {89, -83}, extent = {{-6, -6}, {6, 6}}), iconTransformation(origin = {118, -36}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interfaces.RealOutput y_cup_level annotation(
    Placement(transformation(origin = {81, -65}, extent = {{-6, -6}, {6, 6}}), iconTransformation(origin = {128, -26}, extent = {{-10, -10}, {10, 10}})));
  Modelica.Blocks.Interaction.Show.RealValue disp_cup_level(significantDigits = 3) annotation(
    Placement(transformation(origin = {113, -65}, extent = {{-13, -10}, {13, 10}})));
  Modelica.Blocks.Interaction.Show.RealValue disp_cup_fracLevel(significantDigits = 3) annotation(
    Placement(transformation(origin = {119, -83}, extent = {{-13, -9}, {13, 9}})));
  Real y_sim_T "桶水温(シミュレーション) [degC]";
  Real y_exp_T "桶水温(実験) [degC]";
equation
  y_cup_level = cup.level;
  y_cup_fracLevel = cup.level/cup.height;
//------ 実験との比較 (桶の水温 [degC]) ------
  y_sim_T = cup.medium.T - 273.15;
  y_exp_T = combiTimeTable1.y[1];
//------
  connect(cup.heatPort, convection1.solid) annotation(
    Line(points = {{30, -30}, {0, -30}, {0, 30}, {-42, 30}, {-42, 30}}, color = {191, 0, 0}));
  connect(const.y, convection1.Gc) annotation(
    Line(points = {{-43, 70}, {-51, 70}, {-51, 40}, {-53, 40}}, color = {0, 0, 127}));
  connect(fixedTemperature2.port, convection1.fluid) annotation(
    Line(points = {{-176, -8}, {-119, -8}, {-119, 30}, {-62, 30}}, color = {191, 0, 0}));
  connect(heatCapacitor1.port, thermalConductor1.port_a) annotation(
    Line(points = {{-72, -58}, {-72, -82}, {-52, -82}}, color = {191, 0, 0}));
  connect(thermalConductor2.port_b, heatCapacitor1.port) annotation(
    Line(points = {{-88, -82}, {-72, -82}, {-72, -58}, {-72, -58}}, color = {191, 0, 0}));
  connect(thermalConductor2.port_a, convection2.solid) annotation(
    Line(points = {{-108, -82}, {-132, -82}}, color = {191, 0, 0}));
  connect(thermalConductor2.port_a, convection3.solid) annotation(
    Line(points = {{-108, -82}, {-122, -82}, {-122, -126}, {-132, -126}}, color = {191, 0, 0}));
  connect(convection4.solid, thermalConductor1.port_b) annotation(
    Line(points = {{-12, -84}, {-32, -84}, {-32, -82}}, color = {191, 0, 0}));
  connect(const2.y, convection3.Gc) annotation(
    Line(points = {{-133, -164}, {-143, -164}, {-143, -136}, {-143, -136}}, color = {0, 0, 127}));
  connect(convection3.fluid, fixedTemperature2.port) annotation(
    Line(points = {{-152, -126}, {-176, -126}, {-176, -8}}, color = {191, 0, 0}));
  connect(convection2.fluid, fixedTemperature2.port) annotation(
    Line(points = {{-152, -82}, {-176, -82}, {-176, -8}}, color = {191, 0, 0}));
  connect(convection5.solid, fixedTemperature2.port) annotation(
    Line(points = {{-18, 166}, {-176, 166}, {-176, -8}}, color = {191, 0, 0}));
  connect(valveCmd.y, valveIncompressible1.opening) annotation(
    Line(points = {{102, 48}, {60, 48}, {60, 48}, {58, 48}}, color = {0, 0, 127}));
  connect(const5.y, convection5.Gc) annotation(
    Line(points = {{-8, 142}, {-8, 142}, {-8, 156}, {-8, 156}}, color = {0, 0, 127}));
  connect(convection5.fluid, yakan.heatPort) annotation(
    Line(points = {{2, 166}, {28, 166}, {28, 162}, {30, 162}}, color = {191, 0, 0}));
  connect(convection4.fluid, cup.heatPort) annotation(
    Line(points = {{8, -84}, {28, -84}, {28, -30}, {30, -30}}, color = {191, 0, 0}));
  connect(const4.y, convection4.Gc) annotation(
    Line(points = {{-2, -108}, {-2, -94}}, color = {0, 0, 127}));
  connect(const1.y, convection2.Gc) annotation(
    Line(points = {{-131, -44}, {-136, -44}, {-136, -42}, {-145, -42}, {-145, -70}, {-143, -70}, {-143, -72}}, color = {0, 0, 127}));
  connect(valveIncompressible1.port_b, cup.ports[1]) annotation(
    Line(points = {{50, 38}, {50, 38}, {50, -50}, {50, -50}}, color = {0, 127, 255}));
  connect(pipe.port_b, valveIncompressible1.port_a) annotation(
    Line(points = {{50, 82}, {50, 82}, {50, 58}, {50, 58}}, color = {0, 127, 255}));
  connect(yakan.ports[1], pipe.port_a) annotation(
    Line(points = {{50, 142}, {50, 142}, {50, 102}, {50, 102}}, color = {0, 127, 255}, thickness = 0.5));
  connect(y_cup_level, disp_cup_level.numberPort) annotation(
    Line(points = {{81, -65}, {98, -65}}, color = {0, 0, 127}));
  connect(y_cup_fracLevel, disp_cup_fracLevel.numberPort) annotation(
    Line(points = {{89, -83}, {104, -83}}, color = {0, 0, 127}));
  annotation(
    Documentation(info = "<html>
<p>
82℃のお湯を桶(底面190×100mm, 高さ30mm)に注湯するモデル。
やかん→配管→バルブで注ぎ、桶の水位が20mm付近になるよう
水深が20 mmに達したら閉指令を出します。弁の応答には遅れがあります。
</p>
</html>"),
    uses(Modelica(version = "4.0.0")),
    Diagram(coordinateSystem(extent = {{-250,-212},{220,205}}), graphics = {Text(origin = {104, 145}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "A やかん"), Text(origin = {115, 74}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "B 水位制御"), Text(origin = {104, -30}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "C 桶の水"), Text(origin = {-188, 15}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "D 外気"), Text(origin = {-52, 7}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "① 水面"), Text(origin = {-139, -104}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "② 側面"), Text(origin = {-215, -126}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "③ 底面"), Text(origin = {38, -85}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "④ 内壁"), Text(origin = {-70, -108}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "⑤ 側壁の伝導"), Text(origin = {176, -204}, extent = {{-30, 6}, {30, -6}}, textColor = {0, 95, 95}, textString = "実測水温表"), Text(origin = {135, -65}, extent = {{-5, 5}, {5, -5}}, textString = "[m]"), Text(origin = {146, -83}, extent = {{-9, 7}, {9, -7}}, textString = "[nond]")}),
    Icon(coordinateSystem(extent = {{-200, -200}, {200, 200}})),
    version = "",
    __OpenModelica_commandLineOptions = "",
    experiment(StartTime = 0, StopTime = 3620, Tolerance = 1e-06, Interval = 1));
end CupHotWater002;
