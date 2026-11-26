#!/usr/bin/env python3
"""
Genera el modelo AnyLogic `TaxisTaha.alp` (formato AnyLogic 8.9.x) para el
proyecto de Simulación 2: compañía de taxis, Taha Ej. 18.6-5 y 18.6-6.

El formato XML se tomó de archivos .alp reales guardados por AnyLogic 8.9
(modelos públicos con los mismos bloques de la Process Modeling Library).

Contenido del modelo generado
-----------------------------
* Unidad de tiempo del modelo: horas.
* Agentes: Main, Cliente (variable tLlegada) y Taxi.
* Parámetros de Main: numTaxis, tasaLlamadas, limiteSistema, mediaViajeMin, calentamiento.
* Diagrama de flujo:
    fuente (Source) -> filtroLimite (SelectOutput) -T-> tmsLlegada (TimeMeasureStart)
    -> servicioTaxis (Service + ResourcePool taxis) -> tmeSalida (TimeMeasureEnd)
    -> sinkAtendidos (Sink);   filtroLimite -F-> sinkPerdidos (Sink)
* Estadísticas propias (Wq, Ws, Lq, Ls, utilización, % perdidos, lambda efectiva)
  con eliminación del calentamiento, y valores teóricos de Taha calculados en vivo.
* Dos Time Plots (estado transitorio y convergencia a estado estable).
* Tres experimentos de simulación listos: E1, E2 y E3.

Uso:
    python3 anylogic/generar_alp.py          # escribe anylogic/TaxisTaha/TaxisTaha.alp
"""

from __future__ import annotations

import os
import re

PKG = "taxistaha"
PROCLIB = "com.anylogic.libraries.processmodeling"
ITEM = {  # Id del parámetro genérico de cada bloque de la librería (constante en AnyLogic 8)
    "Source": "1412336242928", "Sink": "1412336242929", "SelectOutput": "1412336242931",
    "Service": "1412336243141", "ResourcePool": "1412336243135",
    "TimeMeasureStart": "1412336243204", "TimeMeasureEnd": "1412336243203",
}
CONVERTERS = [
    "9f7858c9-b2c8-4ead-9244-fd08833f642b", "404652e6-561a-404c-aab2-ab7415f40ef5",
    "6fd6cd57-6dfe-4fc6-be0b-c74065351957", "3325dc48-3ad4-41e3-836f-dfd0e98fe1ed",
    "bb27038a-0f3a-48bb-b235-4a44066a14aa", "3f69ef3d-706e-41a6-8af0-11658c5eef68",
    "3f6fe405-e047-4304-91d6-6eee206d1106", "820d2b51-5b4a-48e7-b0b6-e46418e3c0f2",
    "630818fa-8975-4b70-976f-03180dce01db", "7c7e471c-004e-495e-a4ad-d840620ab38e",
    "3e38ff63-1f70-4ec0-b42c-e879b146785d", "b1eb86e4-14b3-405c-8257-56b80f1b485d",
    "d55f9fb6-86bb-45ea-9db1-79cecfa0ce91", "ab77aafd-8f02-4354-b789-928d45b1f73c",
    "e4f14fd7-1c4a-42e9-b91d-db2415f475db", "6d208120-6c7a-45a6-b411-402f18890d9b",
    "1816cdd0-177c-4973-9e88-dd8b95318556", "5c23f62f-06dc-46ad-8ead-688ec434e3e5",
    "5c7d7990-3f35-41eb-ae16-d0c16098acc6", "02a16c52-a834-4f30-b6af-a6aee51a294e",
    "f0988929-2718-4984-a1b6-c1f2ce152f1f", "1c9d9cfe-ea2b-43f9-8f62-dc31d8ed3ae1",
    "34cb742a-8ba4-47a7-87e6-f2685fe69e97", "4fe10751-c399-4752-94b7-30113ad45070",
    "c13fe5ac-6466-446e-886a-12df1431b1eb", "714f9ca2-426e-4bff-8569-2d18f58fdcf8",
    "045aeb5f-1087-4ac7-9702-a49404e7f7e8", "840e9a0a-de98-4b7d-a172-f9bbda2d6b98",
    "e342358b-75ed-4812-9376-6043fb6cb473", "f3d5ccdc-1bb3-466f-871d-f6b92a26cbb4",
    "59acb6fb-561c-4038-b722-a596a748b3c7", "be7e6726-05c0-4228-821d-a8df91aeb5bc",
    "df4a6a60-9ce8-4c6c-91c0-ad5a5d732259", "47491eb9-4606-42bd-8399-125a2b95fded",
    "9b2d1306-5d19-439a-8f2c-b144dd7e22fa", "ef421152-8732-4f97-9acb-c8e9a6890d5e",
    "d48f8080-25b1-44f5-8322-7bf2712ff974", "6c4de826-daad-4cd4-b703-51dfe803e822",
    "01af22d6-6889-4e98-a3df-e6eddc40fc92", "ea3b3dbe-cca2-4bde-957b-feaef7e18789",
    "e737c8c6-b526-4f88-b89e-554e205b0614", "efd24e87-d7f7-425f-9cb0-3ee17c7b2116",
    "a62607e6-047e-4910-a1ec-5426bf9283b5", "64dceb5b-de05-47c7-8e40-e9b293e80d75",
    "8d51c652-6aee-4de8-ba03-47b289a13ec5", "51d7b5ce-5664-4750-b1a0-fabcdc31e49a",
    "6522e3af-aa9e-421c-b667-e11db73cd8ca", "9ac073a0-7abf-4dff-826f-9c44d4780590",
    "2da9c21c-adc7-405a-a36e-46fbd9dfcd42", "fe4d1053-9c84-4221-bac7-cb489a7064ff",
    "1f005f88-e6d7-4bdc-81fa-3acf4c89cf64", "42dc5a7c-d7b1-4653-92b9-9359b46cc2d4",
    "e25721a9-34f9-479c-a4c3-31f5ec9e117d", "506d1de3-06df-4131-9e88-e43f1768e3d8",
    "e6625695-25a2-43d0-9056-1e9a1a594b1e", "91990287-4edf-4e38-aa6c-66d0e906807b",
    "2216cdd0-177c-5678-9e88-dd8b95312234", "1737c8c6-b526-4dd8-589e-ee4e205b06f4",
    "6a43bef6-8b70-4253-a828-82c3ab399655", "0a27038a-0f3a-48bb-b235-4a44066a1402",
    "0a9ec2c3-5e18-4c0a-a183-fd86d9d9a08b", "2216cdd0-177c-5678-9e88-dd8b95313334",
]

# ---------------------------------------------------------------------------
# Código Java del modelo (también se compila con javac en validar_alp.py)
# ---------------------------------------------------------------------------

JAVA = {
    # --- funciones de Main ---------------------------------------------------
    "integrar": """\
// Acumula las áreas bajo Lq(t), Ls(t) y taxis ocupados(t) desde el último cambio.
// Solo cuenta el tiempo posterior al calentamiento (método de replicación/eliminación).
double t0 = Math.max(tUlt, calentamiento);
double dt = time() - t0;
if (dt > 0) {
    areaLq += nCola * dt;
    areaLs += nSis * dt;
    areaOcup += (nSis - nCola) * dt;
}
tUlt = time();
return dt;""",
    "actualizarIndicadores": """\
// Recalcula los indicadores de estado estable que se ven en pantalla.
integrar();
double T = time() - calentamiento;
if (T > 0) {
    LqProm = areaLq / T;
    LsProm = areaLs / T;
    utilizacionPct = 100.0 * areaOcup / (numTaxis * T);
    lambdaEf = (llegadas - perdidos) / T;
}
WqMin = nWq > 0 ? 60.0 * sumaWq / nWq : 0;
WsMin = nWs > 0 ? 60.0 * sumaWs / nWs : 0;
perdidosPct = llegadas > 0 ? 100.0 * perdidos / llegadas : 0;
return WqMin;""",
    "teorico": """\
// Valores analíticos exactos de Taha (sec. 18.6) para los parámetros actuales.
// k: 0 = Wq (min), 1 = Lq, 2 = Ws (min), 3 = Ls, 4 = utilización (%), 5 = % perdidos
int c = numTaxis;
int N = limiteSistema;
double lam = tasaLlamadas;
double mu = 60.0 / mediaViajeMin;
double rho = lam / mu;
double factC = 1;
for (int i = 2; i <= c; i++) factC *= i;
double lq;
double lamEf;
double pN = 0;
if (N == 0) {
    if (rho / c >= 1) return Double.NaN;
    double s = 0, f = 1;
    for (int n = 0; n < c; n++) {
        if (n > 0) f *= n;
        s += Math.pow(rho, n) / f;
    }
    s += Math.pow(rho, c) / (factC * (1 - rho / c));
    double p0 = 1 / s;
    lq = Math.pow(rho, c + 1) / ((factC / c) * Math.pow(c - rho, 2)) * p0;
    lamEf = lam;
} else {
    double[] q = new double[N + 1];
    double s = 0, f = 1;
    for (int n = 0; n <= N; n++) {
        if (n > 0 && n <= c) f *= n;
        q[n] = n <= c ? Math.pow(rho, n) / f : Math.pow(rho, n) / (factC * Math.pow(c, n - c));
        s += q[n];
    }
    lq = 0;
    for (int n = c + 1; n <= N; n++) lq += (n - c) * q[n] / s;
    pN = q[N] / s;
    lamEf = lam * (1 - pN);
}
double wq = lq / lamEf;
double ws = wq + 1 / mu;
double ls = lq + lamEf / mu;
switch (k) {
    case 0: return wq * 60;
    case 1: return lq;
    case 2: return ws * 60;
    case 3: return ls;
    case 4: return 100 * lamEf / (c * mu);
    default: return 100 * pN;
}""",
    # --- acciones de bloques --------------------------------------------------
    "filtro_onEnter": "((Cliente) agent).tLlegada = time();\nif (time() >= calentamiento) llegadas++;",
    "filtro_condition": "limiteSistema == 0 || nSis < limiteSistema",
    "filtro_onExitTrue": "integrar();\nnSis++;\nnCola++;\nactualizarIndicadores();",
    "filtro_onExitFalse": "if (time() >= calentamiento) perdidos++;\nactualizarIndicadores();",
    "servicio_onEnterDelay": (
        "integrar();\nnCola--;\n"
        "double tLl = ((Cliente) agent).tLlegada;\nif (tLl >= calentamiento) {\n    sumaWq += time() - tLl;\n    nWq++;\n}\n"
        "actualizarIndicadores();"),
    "servicio_onExit": (
        "integrar();\nnSis--;\n"
        "double tLl = ((Cliente) agent).tLlegada;\nif (tLl >= calentamiento) {\n    sumaWs += time() - tLl;\n    nWs++;\n}\n"
        "actualizarIndicadores();"),
}

# Parámetros de Main: nombre, tipo, valor por defecto, x, y
PARAMETROS = [
    ("numTaxis", "int", "4"), ("tasaLlamadas", "double", "16"),
    ("limiteSistema", "int", "0"), ("mediaViajeMin", "double", "12"),
    ("calentamiento", "double", "50"),
]
# Variables de Main: nombre, tipo, valor inicial
VARIABLES = [
    ("nSis", "int", "0"), ("nCola", "int", "0"), ("llegadas", "int", "0"),
    ("perdidos", "int", "0"), ("nWq", "int", "0"), ("nWs", "int", "0"),
    ("sumaWq", "double", "0"), ("sumaWs", "double", "0"), ("areaLq", "double", "0"),
    ("areaLs", "double", "0"), ("areaOcup", "double", "0"), ("tUlt", "double", "0"),
    ("WqMin", "double", "0"), ("WsMin", "double", "0"), ("LqProm", "double", "0"),
    ("LsProm", "double", "0"), ("utilizacionPct", "double", "0"),
    ("perdidosPct", "double", "0"), ("lambdaEf", "double", "0"),
]
ESCENARIOS = [  # nombre, numTaxis, tasaLlamadas, limiteSistema, título
    ("E1_CompaniaIndividual", "2", "8", "0", "E1 (M/M/2):(GD/inf/inf)"),
    ("E2_Consolidada", "4", "16", "0", "E2 (M/M/4):(GD/inf/inf)"),
    ("E3_ListaLimitada", "4", "16", "10", "E3 (M/M/4):(GD/10/inf)"),
]
HORAS_CORRIDA = 1050  # 50 h de calentamiento + 1000 h de estado estable


class Ids:
    def __init__(self, start: int = 1764100000000):
        self.n = start

    def __call__(self) -> int:
        self.n += 1
        return self.n


ID = Ids()


def cd(x: str) -> str:
    assert "]]>" not in x
    return f"<![CDATA[{x}]]>"


def code(x: str) -> str:
    return f'<Value Class="CodeValue"><Code>{cd(x)}</Code></Value>'


def code_unit(x: str, unit: str) -> str:
    return (f'<Value Class="CodeUnitValue"><Code>{cd(x)}</Code>'
            f'<Unit Class="TimeUnits">{cd(unit)}</Unit></Value>')


def param(name: str, value: str | None = None) -> str:
    return f"<Parameter><Name>{cd(name)}</Name>{value or ''}</Parameter>"


def common(name: str, x: int, y: int, public: bool = False, show_label: bool = True,
           lx: int = 10, ly: int = 0) -> str:
    return (f"<Id>{ID()}</Id><Name>{cd(name)}</Name><X>{x}</X><Y>{y}</Y>"
            f"<Label><X>{lx}</X><Y>{ly}</Y></Label>"
            f"<PublicFlag>{str(public).lower()}</PublicFlag><PresentationFlag>true</PresentationFlag>"
            f"<ShowLabel>{str(show_label).lower()}</ShowLabel>")


# ---------------------------------------------------------------------------
# Piezas de una clase de agente
# ---------------------------------------------------------------------------

def generic_parameter() -> tuple[str, int]:
    gp = ID()
    xml_ = (f"<GenericParameter><Id>{gp}</Id><Name>{cd(str(gp))}</Name>"
            f'<GenericParameterValue Class="CodeValue"><Code>{cd("T extends Agent")}</Code></GenericParameterValue>'
            f"<GenericParameterLabel>{cd('Generic parameter:')}</GenericParameterLabel></GenericParameter>")
    return xml_, gp


def agent_props() -> str:
    def cu(tag, v, cls, u):
        return f'<{tag} Class="CodeUnitValue"><Code>{cd(v)}</Code><Unit Class="{cls}">{cd(u)}</Unit></{tag}>'
    return ("<AgentProperties><EnvironmentDefinesInitialLocation>true</EnvironmentDefinesInitialLocation>"
            "<RotateAnimationTowardsMovement>true</RotateAnimationTowardsMovement>"
            "<RotateAnimationVertically>false</RotateAnimationVertically>"
            + cu("VelocityCode", "10", "SpeedUnits", "MPS")
            + cu("PhysicalLength", "1", "LengthUnits", "METER")
            + cu("PhysicalWidth", "1", "LengthUnits", "METER")
            + cu("PhysicalHeight", "1", "LengthUnits", "METER")
            + "</AgentProperties>"
            "<EnvironmentProperties><EnableSteps>false</EnableSteps>"
            + cu("StepDurationCode", "1.0", "TimeUnits", "SECOND")
            + "<SpaceType>CONTINUOUS</SpaceType><WidthCode>" + cd("500") + "</WidthCode>"
            "<HeightCode>" + cd("500") + "</HeightCode><ZHeightCode>" + cd("0") + "</ZHeightCode>"
            "<ColumnsCountCode>" + cd("100") + "</ColumnsCountCode><RowsCountCode>" + cd("100") + "</RowsCountCode>"
            "<NeigborhoodType>MOORE</NeigborhoodType><LayoutType>USER_DEF</LayoutType>"
            "<LayoutTypeApplyOnStartup>true</LayoutTypeApplyOnStartup>"
            "<NetworkType>USER_DEF</NetworkType><NetworkTypeApplyOnStartup>true</NetworkTypeApplyOnStartup>"
            "<ConnectionsPerAgentCode>" + cd("2") + "</ConnectionsPerAgentCode>"
            "<ConnectionsRangeCode>" + cd("50") + "</ConnectionsRangeCode>"
            "<NeighborLinkFractionCode>" + cd("0.95") + "</NeighborLinkFractionCode>"
            "<MCode>" + cd("10") + "</MCode></EnvironmentProperties>"
            "<DatasetsCreationProperties><AutoCreate>true</AutoCreate>"
            "<OccurrenceAtTime>true</OccurrenceAtTime><OccurrenceDate>1764115200000</OccurrenceDate>"
            + cu("OccurrenceTime", "0", "TimeUnits", "HOUR")
            + cu("RecurrenceCode", "1", "TimeUnits", "HOUR")
            + "</DatasetsCreationProperties>"
            f"<ScaleRuler><Id>{ID()}</Id><Name>{cd('scale')}</Name><X>0</X><Y>-150</Y>"
            "<PublicFlag>false</PublicFlag><PresentationFlag>false</PresentationFlag><ShowLabel>false</ShowLabel>"
            "<DrawMode>SHAPE_DRAW_2D3D</DrawMode><Length>100</Length><Rotation>0</Rotation>"
            "<ScaleType>BASED_ON_LENGTH</ScaleType><ModelLength>10</ModelLength><LengthUnits>METER</LengthUnits>"
            "<Scale>10</Scale><InheritedFromParentAgentType>true</InheritedFromParentAgentType></ScaleRuler>")


def agent_links(link_id: int) -> str:
    return (f"<AgentLinks><AgentLink><Id>{link_id}</Id><Name>{cd('connections')}</Name>"
            "<X>50</X><Y>-50</Y><Label><X>15</X><Y>0</Y></Label><PublicFlag>false</PublicFlag>"
            "<PresentationFlag>true</PresentationFlag><ShowLabel>true</ShowLabel>"
            "<HandleReceiveInConnections>false</HandleReceiveInConnections>"
            "<AgentLinkType>COLLECTION_OF_LINKS</AgentLinkType><AgentLinkBidirectional>true</AgentLinkBidirectional>"
            f"<MessageType>{cd('Object')}</MessageType><LineStyle>SOLID</LineStyle><LineWidth>1</LineWidth>"
            "<LineColor>-16777216</LineColor><LineZOrder>UNDER_AGENTS</LineZOrder><LineArrow>NONE</LineArrow>"
            "<LineArrowPosition>END</LineArrowPosition></AgentLink></AgentLinks>")


def level(level_id: int, shapes: str) -> str:
    inner = f"<Presentation>{shapes}</Presentation>" if shapes else ""
    return (f"<Presentation><Level><Id>{level_id}</Id><Name>{cd('level')}</Name><X>0</X><Y>0</Y>"
            "<Label><X>10</X><Y>0</Y></Label><PublicFlag>true</PublicFlag><PresentationFlag>true</PresentationFlag>"
            "<ShowLabel>false</ShowLabel><DrawMode>SHAPE_DRAW_2D3D</DrawMode><Z>0</Z>"
            f"<LevelVisibility>DIM_NON_CURRENT</LevelVisibility>{inner}</Level></Presentation>")


def parameter_var(name: str, typ: str, default: str, x: int, y: int) -> str:
    return (f'<Variable Class="Parameter">{common(name, x, y)}'
            '<Properties SaveInSnapshot="true" ModificatorType="STATIC">'
            f"<Type>{cd(typ)}</Type><UnitType>{cd('NONE')}</UnitType><SdArray>false</SdArray>"
            f'<DefaultValue Class="CodeValue"><Code>{cd(default)}</Code></DefaultValue>'
            f"<ParameterEditor><Id>{ID()}</Id><EditorContolType>TEXT_BOX</EditorContolType>"
            f"<MinSliderValue>{cd('0')}</MinSliderValue><MaxSliderValue>{cd('100')}</MaxSliderValue>"
            "<DelimeterType>NO_DELIMETER</DelimeterType></ParameterEditor></Properties></Variable>")


def plain_var(name: str, typ: str, init: str, x: int, y: int) -> str:
    return (f'<Variable Class="PlainVariable">{common(name, x, y)}'
            '<Properties SaveInSnapshot="true" Constant="false" AccessType="public" StaticVariable="false">'
            f'<Type>{cd(typ)}</Type><InitialValue Class="CodeValue"><Code>{cd(init)}</Code></InitialValue>'
            "</Properties></Variable>")


def function(name: str, body: str, x: int, y: int, params: list[tuple[str, str]] = ()) -> str:
    ps = "".join(f"<Parameter><Name>{cd(n)}</Name><Type>{cd(t)}</Type></Parameter>" for n, t in params)
    return ('<Function AccessType="default" StaticFunction="false">'
            f"<ReturnModificator>RETURNS_VALUE</ReturnModificator><ReturnType>{cd('double')}</ReturnType>"
            f"{common(name, x, y)}{ps}<Body>{cd(body)}</Body></Function>")


def text(name: str, x: int, y: int, txt: str, size: int = 12, color: int = -16777216, bold: bool = False) -> str:
    return (f"<Text>{common(name, x, y, public=True, show_label=False)}"
            "<DrawMode>SHAPE_DRAW_2D3D</DrawMode><EmbeddedIcon>false</EmbeddedIcon><Z>0</Z>"
            f"<Rotation>0.0</Rotation><Color>{color}</Color><Text>{cd(txt)}</Text>"
            f"<Font><Name>SansSerif</Name><Size>{size}</Size><Style>{1 if bold else 0}</Style></Font>"
            "<Alignment>LEFT</Alignment></Text>")


def time_plot(name: str, x: int, y: int, series: list[tuple[str, str, int]], ventana: str,
              recurrencia_h: str, muestras: int, w: int = 460, h: int = 260) -> str:
    ds = ""
    for i, (titulo, expr, color) in enumerate(series):
        ds += (f"<DatasetExpression><Title>{cd(titulo)}</Title><Id>{ID()}</Id>"
               f"<Expression>{cd(f'{name}_ds{i}')}</Expression><Color>{color}</Color>"
               f"<Expression2>{cd(expr)}</Expression2><Expression2Flag>true</Expression2Flag>"
               "<PointStyle>NONE</PointStyle><LineWidth>1.5</LineWidth></DatasetExpression>")
    return (f"<TimePlot>{common(name, x, y, public=True, show_label=False, lx=0, ly=-10)}"
            "<DrawMode>SHAPE_DRAW_2D3D</DrawMode><AutoUpdate>true</AutoUpdate>"
            f"<RecurrenceProperties><Id>{ID()}</Id><OccurrenceAtTime>true</OccurrenceAtTime>"
            "<OccurrenceDate>1764115200000</OccurrenceDate>"
            f'<OccurrenceTime Class="CodeUnitValue"><Code>{cd("0")}</Code><Unit Class="TimeUnits">{cd("HOUR")}</Unit></OccurrenceTime>'
            f'<RecurrenceCode Class="CodeUnitValue"><Code>{cd(recurrencia_h)}</Code><Unit Class="TimeUnits">{cd("HOUR")}</Unit></RecurrenceCode>'
            "</RecurrenceProperties><EmbeddedIcon>false</EmbeddedIcon>"
            f"<Width>{w}</Width><Height>{h}</Height><BackgroundColor/><BorderColor/>"
            f"<ChartArea><XOffset>50</XOffset><YOffset>20</YOffset><Width>{w - 70}</Width><Height>{h - 90}</Height>"
            "<BackgroundColor>-1</BackgroundColor><BorderColor>-16777216</BorderColor>"
            "<GridColor>-12566464</GridColor></ChartArea>"
            "<Legend><Place>SOUTH</Place><TextColor>-16777216</TextColor><Size>45</Size></Legend>"
            "<Labels><HorLabelsPosition>DEFAULT</HorLabelsPosition><VerLabelsPosition>DEFAULT</VerLabelsPosition>"
            "<TextColor>-12566464</TextColor></Labels><ShowLegend>true</ShowLegend>"
            "<TimeWindowsMovementType>MOVEMENT_WITH_TIME</TimeWindowsMovementType>"
            "<TimeWindowUnits>MODEL_TIME_UNIT</TimeWindowUnits>"
            f"<VerScaleFromExpression>{cd('0')}</VerScaleFromExpression>"
            f"<VerScaleToExpression>{cd('1')}</VerScaleToExpression><VerScaleType>AUTO</VerScaleType>"
            f"<DrawLine>true</DrawLine><Interpolation>LINEAR</Interpolation>{ds}"
            f"<SamplesToKeep>{muestras}</SamplesToKeep><TimeWindowExpression>{cd(ventana)}</TimeWindowExpression>"
            "<FillAreaUnderLine>false</FillAreaUnderLine><LabelFormat>MODEL_TIME_UNITS</LabelFormat></TimePlot>")


def entity_embedded(cls: str, cls_gp: int) -> str:
    def cv(tag, v):
        return f'<{tag} Class="CodeValue"><Code>{cd(v)}</Code></{tag}>'
    return ("<EntityEmbeddedObject>"
            f"<ActiveObjectClass><PackageName>{cd(PKG)}</PackageName><ClassName>{cd(cls)}</ClassName></ActiveObjectClass>"
            "<GenericParameterSubstitute><GenericParameterSubstituteReference>"
            f"<PackageName>{cd(PKG)}</PackageName><ClassName>{cd(cls)}</ClassName><ItemName>{cd(str(cls_gp))}</ItemName>"
            "</GenericParameterSubstituteReference></GenericParameterSubstitute><Parameters></Parameters>"
            "<ReplicationFlag>true</ReplicationFlag>" + cv("Replication", "100")
            + "<CollectionType>ARRAY_LIST_BASED</CollectionType><InitialLocationType>AT_ANIMATION_POSITION</InitialLocationType>"
            + cv("XCode", "0") + cv("YCode", "0") + cv("ZCode", "0") + cv("ColumnCode", "0") + cv("RowCode", "0")
            + cv("LatitudeCode", "0") + cv("LongitudeCode", "0") + cv("LocationNameCode", '""')
            + "<InitializationType>LOAD_FROM_DATABASE</InitializationType>"
            "<InitializationDatabaseTableQuery><TableReference></TableReference></InitializationDatabaseTableQuery>"
            "<InitializationDatabaseType>ONE_AGENT_PER_DATABASE_RECORD</InitializationDatabaseType>"
            "<QuantityColumn></QuantityColumn></EntityEmbeddedObject>")


def block(name: str, cls: str, x: int, y: int, params: str) -> str:
    def cv(tag, v):
        return f'<{tag} Class="CodeValue"><Code>{cd(v)}</Code></{tag}>'
    return (f"<EmbeddedObject>{common(name, x, y, lx=-10, ly=-20)}"
            f"<ActiveObjectClass><PackageName>{cd(PROCLIB)}</PackageName><ClassName>{cd(cls)}</ClassName></ActiveObjectClass>"
            "<GenericParameterSubstitute><GenericParameterSubstituteReference>"
            f"<PackageName>{cd(PROCLIB)}</PackageName><ClassName>{cd(cls)}</ClassName><ItemName>{cd(ITEM[cls])}</ItemName>"
            "</GenericParameterSubstituteReference></GenericParameterSubstitute>"
            f"<Parameters>{params}</Parameters>"
            "<ReplicationFlag>false</ReplicationFlag>" + cv("Replication", "100")
            + "<CollectionType>ARRAY_LIST_BASED</CollectionType><InitialLocationType>AT_ANIMATION_POSITION</InitialLocationType>"
            + cv("XCode", "0") + cv("YCode", "0") + cv("ZCode", "0") + cv("ColumnCode", "0") + cv("RowCode", "0")
            + cv("LatitudeCode", "0") + cv("LongitudeCode", "0") + cv("LocationNameCode", '""')
            + "<InitializationType>SPECIFIED_NUMBER</InitializationType>"
            "<InitializationDatabaseTableQuery><TableReference></TableReference></InitializationDatabaseTableQuery>"
            "<InitializationDatabaseType>ONE_AGENT_PER_DATABASE_RECORD</InitializationDatabaseType>"
            "<QuantityColumn></QuantityColumn></EmbeddedObject>")


# Desplazamiento de los puertos respecto a la posición del bloque (tomado de modelos AnyLogic 8.9)
PUERTOS = {
    ("Source", "out"): (30, 10), ("SelectOutput", "in"): (10, 10), ("SelectOutput", "outT"): (30, 10),
    ("SelectOutput", "outF"): (20, 20), ("TimeMeasureStart", "in"): (0, 20),
    ("TimeMeasureStart", "out"): (10, 20), ("Service", "in"): (0, 20), ("Service", "out"): (40, 20),
    ("TimeMeasureEnd", "in"): (0, 20), ("TimeMeasureEnd", "out"): (30, 20), ("Sink", "in"): (0, 10),
}


def connector(idx: int, src: tuple, sport: str, dst: tuple, dport: str) -> str:
    (sn, sc, sx, sy), (dn, dc, dx, dy) = src, dst
    ox, oy = PUERTOS[(sc, sport)]
    ix, iy = PUERTOS[(dc, dport)]
    x0, y0 = sx + ox, sy + oy
    x1, y1 = dx + ix - x0, dy + iy - y0
    pts = [(0, 0), (x1, y1)] if y1 == 0 else [(0, 0), (0, y1), (x1, y1)]
    ptxt = "".join(f"<Point><X>{a}</X><Y>{b}</Y></Point>" for a, b in pts)
    ref = lambda n: (f"<PackageName>{cd(PKG)}</PackageName><ClassName>{cd('Main')}</ClassName>"
                     f"<ItemName>{cd(n)}</ItemName>")
    lib = lambda c, p: (f"<PackageName>{cd(PROCLIB)}</PackageName><ClassName>{cd(c)}</ClassName>"
                        f"<ItemName>{cd(p)}</ItemName>")
    return (f"<Connector>{common(f'connector{idx}', x0, y0, show_label=False)}"
            f"<SourceEmbeddedObjectReference>{ref(sn)}</SourceEmbeddedObjectReference>"
            f"<SourceConnectableItemReference>{lib(sc, sport)}</SourceConnectableItemReference>"
            f"<TargetEmbeddedObjectReference>{ref(dn)}</TargetEmbeddedObjectReference>"
            f"<TargetConnectableItemReference>{lib(dc, dport)}</TargetConnectableItemReference>"
            f"<Points>{ptxt}</Points></Connector>")


def active_class(name: str, gp_xml: str, body: str, level_shapes: str = "") -> str:
    cls_id, link_id, level_id = ID(), ID(), ID()
    return (f"<ActiveObjectClass><Id>{cls_id}</Id><Name>{cd(name)}</Name><Generic>false</Generic>{gp_xml}"
            "<FlowChartsUsage>ENTITY</FlowChartsUsage><SamplesToKeep>100</SamplesToKeep>"
            "<LimitNumberOfArrayElements>false</LimitNumberOfArrayElements><ElementsLimitValue>100</ElementsLimitValue>"
            "<MakeDefaultViewArea>true</MakeDefaultViewArea><SceneGridColor/><SceneBackgroundColor/>"
            f"<SceneSkybox>null</SceneSkybox>{agent_props()}<CurrentLevel>{level_id}</CurrentLevel>"
            f"<ConnectionsId>{link_id}</ConnectionsId>"
            + body.replace("@@LINKS@@", agent_links(link_id))
            + level(level_id, level_shapes) + "</ActiveObjectClass>"), cls_id


# ---------------------------------------------------------------------------
# Modelo completo
# ---------------------------------------------------------------------------

def construir() -> str:
    gp_cliente_xml, gp_cliente = generic_parameter()
    gp_taxi_xml, gp_taxi = generic_parameter()
    gp_main_xml, _ = generic_parameter()

    # --- agentes Cliente y Taxi ---
    cliente_xml, _ = active_class(
        "Cliente", gp_cliente_xml,
        "<Variables>" + plain_var("tLlegada", "double", "0", 50, 50) + "</Variables>@@LINKS@@")
    taxi_xml, _ = active_class("Taxi", gp_taxi_xml, "@@LINKS@@")

    # --- bloques del diagrama de flujo (fila principal en y = 100) ---
    Y = 100
    pos = {
        "fuente": ("fuente", "Source", 40, Y),
        "filtroLimite": ("filtroLimite", "SelectOutput", 140, Y),
        "tmsLlegada": ("tmsLlegada", "TimeMeasureStart", 250, Y - 10),
        "servicioTaxis": ("servicioTaxis", "Service", 340, Y - 10),
        "tmeSalida": ("tmeSalida", "TimeMeasureEnd", 460, Y - 10),
        "sinkAtendidos": ("sinkAtendidos", "Sink", 570, Y),
        "sinkPerdidos": ("sinkPerdidos", "Sink", 150, Y + 80),
        "taxis": ("taxis", "ResourcePool", 345, Y + 80),
    }
    b = ""
    b += block("fuente", "Source", *pos["fuente"][2:], params=(
        param("arrivalType", code("self.INTERARRIVAL_TIME"))
        + param("rate")
        + param("interarrivalTime", code_unit("exponential(tasaLlamadas)", "HOUR"))
        + param("newEntity", '<Value Class="EntityCodeValue"><IsAgentEntity>true</IsAgentEntity>'
                + entity_embedded("Cliente", gp_cliente) + "</Value>")))
    b += block("filtroLimite", "SelectOutput", *pos["filtroLimite"][2:], params=(
        param("conditionIsProbabilistic", code("false"))
        + param("condition", code(JAVA["filtro_condition"]))
        + param("probability") + param("onAtEnter")
        + param("onEnter", code(JAVA["filtro_onEnter"]))
        + param("onExitTrue", code(JAVA["filtro_onExitTrue"]))
        + param("onExitFalse", code(JAVA["filtro_onExitFalse"]))))
    b += block("tmsLlegada", "TimeMeasureStart", *pos["tmsLlegada"][2:], params=param("onEnter"))
    b += block("servicioTaxis", "Service", *pos["servicioTaxis"][2:], params=(
        param("seizeFromOnePool")
        + param("resourceSets", code("{ { taxis } }"))
        + param("resourcePool") + param("resourceQuantity") + param("seizePolicy")
        + param("queueCapacity", code("100"))
        + param("maximumCapacity", code("true"))
        + param("delayTime", code_unit("exponential(1.0 / mediaViajeMin)", "MINUTE"))
        + param("onEnterDelay", code(JAVA["servicio_onEnterDelay"]))
        + param("onExit", code(JAVA["servicio_onExit"]))))
    b += block("tmeSalida", "TimeMeasureEnd", *pos["tmeSalida"][2:], params=(
        param("startObjects", code("{ tmsLlegada }")) + param("datasetCapacity", code("2000"))
        + param("onEnter")))
    b += block("sinkAtendidos", "Sink", *pos["sinkAtendidos"][2:], params=param("onEnter") + param("destroyEntity"))
    b += block("sinkPerdidos", "Sink", *pos["sinkPerdidos"][2:], params=param("onEnter") + param("destroyEntity"))
    b += block("taxis", "ResourcePool", *pos["taxis"][2:], params=(
        param("type") + param("capacityDefinitionType")
        + param("capacity", code("numTaxis"))
        + param("newUnit", '<Value Class="EntityCodeValue"><IsAgentEntity>true</IsAgentEntity>'
                + entity_embedded("Taxi", gp_taxi) + "</Value>")))

    P = {k: v for k, v in pos.items()}
    conns = [
        (P["fuente"], "out", P["filtroLimite"], "in"),
        (P["filtroLimite"], "outT", P["tmsLlegada"], "in"),
        (P["filtroLimite"], "outF", P["sinkPerdidos"], "in"),
        (P["tmsLlegada"], "out", P["servicioTaxis"], "in"),
        (P["servicioTaxis"], "out", P["tmeSalida"], "in"),
        (P["tmeSalida"], "out", P["sinkAtendidos"], "in"),
    ]
    c = "".join(connector(i, *cn) for i, cn in enumerate(conns))

    # --- parámetros, variables y funciones (columna derecha) ---
    v = ""
    for i, (n, t, d) in enumerate(PARAMETROS):
        v += parameter_var(n, t, d, 700, 40 + 25 * i)
    for i, (n, t, d) in enumerate(VARIABLES):
        col, fila = divmod(i, 10)
        v += plain_var(n, t, d, 870 + 170 * col, 40 + 25 * fila)
    f = (function("integrar", JAVA["integrar"], 700, 200)
         + function("actualizarIndicadores", JAVA["actualizarIndicadores"], 700, 225)
         + function("teorico", JAVA["teorico"], 700, 250, params=[("k", "int")]))

    # --- presentación: textos y gráficas ---
    azul, naranja, verde, gris, rojo = -16776961, -26368, -16744448, -8355712, -65536
    shapes = (
        text("titulo", 40, -60, "Compañía de taxis — Taha Ej. 18.6-5 y 18.6-6 (Simulación 2, IPN)", 20, bold=True)
        + text("subtitulo", 40, -30,
               "Taxis = servidores, viaje = servicio Exp(12 min). Elige el experimento E1, E2 o E3 al correr.", 12, gris)
        + text("ayuda", 700, 0,
               "Indicadores de estado estable (después del calentamiento): WqMin, WsMin, LqProm, LsProm,\n"
               "utilizacionPct, perdidosPct, lambdaEf. Compáralos con teorico(k) y con la tabla del README.", 11, gris)
        + time_plot("plotTransitorio", 40, 240, [
            ("Lq(t) clientes en lista", "nCola", azul),
            ("Taxis ocupados", "nSis - nCola", naranja),
            ("Lq teórico (Taha)", "teorico(1)", gris)], ventana="50", recurrencia_h="0.1", muestras=600)
        + time_plot("plotEstable", 520, 240, [
            ("Wq promedio (min)", "WqMin", azul),
            ("Wq teórico Taha (min)", "teorico(0)", gris),
            ("% perdidos", "perdidosPct", rojo),
            ("Utilización (%) / 10", "utilizacionPct / 10", verde)],
            ventana=str(HORAS_CORRIDA), recurrencia_h="1", muestras=HORAS_CORRIDA + 50)
    )
    main_body = (f"<Variables>{v}</Variables><Connectors>{c}</Connectors><Functions>{f}</Functions>"
                 f"@@LINKS@@<EmbeddedObjects>{b}</EmbeddedObjects>")
    main_xml, main_id = active_class("Main", gp_main_xml, main_body, shapes)

    # --- experimentos ---
    def experimento(nombre: str, valores: dict[str, str], titulo: str) -> str:
        ps = "".join(f"<Parameter><ParameterName>{cd(k)}</ParameterName>"
                     f'<ParameterValue Class="CodeValue"><Code>{cd(val)}</Code></ParameterValue></Parameter>'
                     for k, val in valores.items())
        return (f'<SimulationExperiment ActiveObjectClassId="{main_id}"><Id>{ID()}</Id><Name>{cd(nombre)}</Name>'
                f"<CommandLineArguments>{cd('')}</CommandLineArguments><MaximumMemory>512</MaximumMemory>"
                "<RandomNumberGenerationType>fixedSeed</RandomNumberGenerationType>"
                "<CustomGeneratorCode>new Random()</CustomGeneratorCode><SeedValue>1</SeedValue>"
                "<SelectionModeForSimultaneousEvents>LIFO</SelectionModeForSimultaneousEvents>"
                f"<VmArgs>{cd('')}</VmArgs><LoadRootFromSnapshot>false</LoadRootFromSnapshot>"
                f"<Parameters>{ps}</Parameters>"
                "<PresentationProperties><EnableZoomAndPanning>true</EnableZoomAndPanning>"
                f"<ExecutionMode>{cd('realTimeScaled')}</ExecutionMode><Title>{cd('TaxisTaha : ' + titulo)}</Title>"
                "<EnableDeveloperPanel>true</EnableDeveloperPanel><ShowDeveloperPanelOnStart>false</ShowDeveloperPanelOnStart>"
                "<RealTimeScale>10.0</RealTimeScale></PresentationProperties>"
                f"<ModelTimeProperties><StopOption>{cd('Stop at specified time')}</StopOption>"
                f"<InitialDate>{cd('1764115200000')}</InitialDate><InitialTime>{cd('0.0')}</InitialTime>"
                f"<FinalDate>{cd(str(1764115200000 + HORAS_CORRIDA * 3600000))}</FinalDate>"
                f"<FinalTime>{cd(f'{HORAS_CORRIDA}.0')}</FinalTime></ModelTimeProperties>"
                "<BypassInitialScreen>true</BypassInitialScreen></SimulationExperiment>")

    exps = "".join(experimento(n, {"numTaxis": c_, "tasaLlamadas": l_, "limiteSistema": N_}, t)
                   for n, c_, l_, N_, t in ESCENARIOS)

    convs = "".join(f"<Uuid>{u}</Uuid>" for u in CONVERTERS)
    doc = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<!--\n*************************************************\n\t         AnyLogic Project File\n"
        "*************************************************\n-->"
        '<AnyLogicWorkspace WorkspaceVersion="1.9" AnyLogicVersion="8.9.8.202602271015" AlpVersion="8.9.7">'
        f"<Model><Id>{ID()}</Id><Name>{cd('TaxisTaha')}</Name><EngineVersion>6</EngineVersion>"
        f"<JavaPackageName>{cd(PKG)}</JavaPackageName><ModelTimeUnit>{cd('Hour')}</ModelTimeUnit>"
        f"<Folders></Folders><ActiveObjectClasses>{main_xml}{cliente_xml}{taxi_xml}</ActiveObjectClasses>"
        "<DifferentialEquationsMethod>EULER</DifferentialEquationsMethod>"
        "<MixedEquationsMethod>RK45_NEWTON</MixedEquationsMethod>"
        "<AlgebraicEquationsMethod>MODIFIED_NEWTON</AlgebraicEquationsMethod>"
        "<AbsoluteAccuracy>1.0E-5</AbsoluteAccuracy><FixedTimeStep>0.001</FixedTimeStep>"
        "<RelativeAccuracy>1.0E-5</RelativeAccuracy><TimeAccuracy>1.0E-5</TimeAccuracy>"
        "<InspectionWindowColorTheme>DEFAULT</InspectionWindowColorTheme>"
        f"<Frame><Id>{ID()}</Id><Width>1200</Width><Height>650</Height></Frame>"
        f"<Database><Id>{ID()}</Id><Logging>false</Logging><AutoExport>false</AutoExport>"
        "<ShutdownCompact>false</ShutdownCompact><ImportSettings></ImportSettings>"
        "<ExportSettings></ExportSettings></Database>"
        f'<RunConfiguration ActiveObjectClassId="{main_id}"><Id>{ID()}</Id><Name>{cd("RunConfiguration")}</Name>'
        f"<MaximumMemory>512</MaximumMemory><ModelTimeProperties><StopOption>{cd('Stop at specified time')}</StopOption>"
        f"<InitialDate>{cd('1764115200000')}</InitialDate><InitialTime>{cd('0.0')}</InitialTime>"
        f"<FinalDate>{cd(str(1764115200000 + HORAS_CORRIDA * 3600000))}</FinalDate>"
        f"<FinalTime>{cd(f'{HORAS_CORRIDA}.0')}</FinalTime></ModelTimeProperties>"
        "<AnimationProperties><StopNever>true</StopNever><ExecutionMode>realTimeScaled</ExecutionMode>"
        "<RealTimeScale>10.0</RealTimeScale><EnableZoomAndPanning>true</EnableZoomAndPanning>"
        "<EnableDeveloperPanel>false</EnableDeveloperPanel><ShowDeveloperPanelOnStart>false</ShowDeveloperPanelOnStart>"
        "</AnimationProperties><Inputs></Inputs><Outputs></Outputs></RunConfiguration>"
        f"<Experiments>{exps}</Experiments>"
        "<RequiredLibraryReference><LibraryName>"
        + cd("com.anylogic.libraries.modules.markup_descriptors")
        + "</LibraryName><VersionMajor>1</VersionMajor><VersionMinor>0</VersionMinor>"
        "<VersionBuild>0</VersionBuild></RequiredLibraryReference>"
        "<RequiredLibraryReference><LibraryName>" + cd(PROCLIB)
        + "</LibraryName><VersionMajor>8</VersionMajor><VersionMinor>0</VersionMinor>"
        "<VersionBuild>5</VersionBuild></RequiredLibraryReference>"
        f"</Model><ConvertersApplied>{convs}</ConvertersApplied></AnyLogicWorkspace>"
    )
    return formatear(doc)


def formatear(doc: str) -> str:
    """Sangra el XML con tabuladores sin tocar el contenido de texto ni de CDATA.

    Un elemento cuyo contenido es solo texto/CDATA queda en una línea; los
    elementos con hijos se abren y cierran en líneas propias.
    """
    tokens = re.findall(r"<!\[CDATA\[.*?\]\]>|<!--.*?-->|<\?.*?\?>|<[^>]+>|[^<]+", doc, re.S)
    lineas: list[str] = []
    nivel = 0
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t.startswith("<?") or t.startswith("<!--"):
            lineas.append(t)
        elif t.startswith("</"):
            nivel -= 1
            lineas.append("\t" * nivel + t)
        elif t.startswith("<") and not t.startswith("<![CDATA[") and t.endswith("/>"):
            lineas.append("\t" * nivel + t)
        elif t.startswith("<") and not t.startswith("<![CDATA["):
            # ¿elemento simple <a>texto</a> o <a><![CDATA[..]]></a>?
            j = i + 1
            contenido = ""
            while j < len(tokens) and not tokens[j].startswith("<") or (
                    j < len(tokens) and tokens[j].startswith("<![CDATA[")):
                contenido += tokens[j]
                j += 1
            if j < len(tokens) and tokens[j].startswith("</"):
                lineas.append("\t" * nivel + t + contenido + tokens[j])
                i = j
            else:
                lineas.append("\t" * nivel + t)
                nivel += 1
        else:  # texto suelto entre elementos (solo espacios en este generador)
            if t.strip():
                lineas.append("\t" * nivel + t)
        i += 1
    assert nivel == 0, nivel
    return "\n".join(lineas)


def main() -> None:
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "TaxisTaha")
    os.makedirs(destino, exist_ok=True)
    ruta = os.path.join(destino, "TaxisTaha.alp")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(construir() + "\n")
    print("Modelo generado:", ruta)


if __name__ == "__main__":
    main()
