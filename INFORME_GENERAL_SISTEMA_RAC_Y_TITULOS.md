# 🏛️ Informe General Institucional
## Sistema Provincial de Registro Anual de Calificaciones (RAC), Legajo Digital y Circuito de Certificación Oficial con Código QR
**Ministerio de Educación de la Provincia de Jujuy**  
**Secretaría de Gestión Educativa · Dirección de Educación Técnico Profesional (DETP) · Dirección de Títulos**

---

- **Acceso Oficial al Sistema en Producción:** `https://libro-matriz.onrender.com`
- **Repositorio Institucional:** `https://github.com/ingjjuarez1/Libro-Matriz`
- **Alcance:** la totalidad de las **Escuelas Profesionales (EP)**, **Centros de Formación Profesional (CFP)**, **Aulas Talleres Móviles (ATM)** y **Centros de Capacitación Laboral** de las Regiones I a VII de la Provincia de Jujuy.

---

## 1. Historia: De las Planillas Excel Aisladas al Sistema Provincial Unificado

Durante años, la gestión académica y la emisión de certificados de Formación Profesional en la Provincia de Jujuy se sostuvieron sobre herramientas fragmentadas:
1. **El "Viejo Excel con Macros (`.xlsm`)" y los libros en papel:** cada institución trabajaba en archivos locales (`Portada`, `Estudiantes`, `Reg Notas`, `Datos2`, `Acta Examen`, `L Matriz`) guardados en computadoras individuales o pendrives.
2. **Problemas históricos que afectaban a las escuelas y a los egresados:**
   - **Desconexión entre módulos y documentos:** un error de fórmula o una macro bloqueada impedía que las notas de los módulos pasaran correctamente al Acta de Examen o al Certificado.
   - **Traslados físicos y demoras:** el personal administrativo y directivo de localidades del interior (La Quiaca, Abra Pampa, Tilcara, El Aguilar, Susques, Yuto, Calilegua, Libertador, San Pedro, Perico, Palpalá, Volcán, Fraile Pintado) debía viajar repetidas veces con carpetas de papel y archivos sueltos para que la Dirección de Títulos revisara errores formales (un nombre mal escrito, un DNI con un dígito erróneo o una resolución faltante).
   - **Falta de trazabilidad y riesgo de pérdida:** si una computadora de la escuela se dañaba, se perdían años de registros históricos de egresados, dificultando la emisión de duplicados o la verificación de certificados ante empleadores.
   - **Ausencia de validación pública inmediata:** no existía un mecanismo digital para que una empresa, organismo público o ciudadano verificara al instante con su celular la autenticidad de un certificado de Formación Profesional.

Con el impulso de la **Secretaría de Gestión Educativa**, la **Coordinación de la Dirección de Educación Técnico Profesional (DETP)** y la **Dirección de Títulos**, nació este proyecto de transformación digital: **unificar en una plataforma web oficial toda la trayectoria del estudiante**, respetando la tradición normativa del soporte papel pero eliminando las barreras burocráticas mediante validación previa en línea, legajo digital por alumno y numeración única provincial.

---

## 2. Fundamento Pedagógico, Administrativo y Normativo

El sistema se fundamenta en cuatro pilares institucionales:

### 2.1. Marco Normativo Nacional y Provincial
- **Ley de Educación Nacional N° 26.206** y **Ley de Educación Técnico Profesional N° 26.058**.
- **Ley Provincial de Educación de Jujuy N° 5807**.
- **Diseños Curriculares Jurisdiccionales y Marcos de Referencia** (Resoluciones Ministeriales jurisdiccionales y de Validez Nacional del Ministerio de Educación).

### 2.2. Integridad e Inmutabilidad del Dato Académico ("Fuente Única de Verdad")
- **Sincronización automática entre documentos:** el **Acta de Examen** (notas Teórica, Práctica y Definitiva, Libro, Folio, Fecha y Tribunal Examinador) alimenta automáticamente la **Calificación Final** del **Registro Anual de Calificaciones (RAC)**, la **Planilla de Nómina de Egresados** y el **Certificado Oficial**.
- **Regla de Certificación Oficial:** solo pueden solicitar y recibir certificado oficial los estudiantes académicamente aprobados (**calificación >= 7 en sus módulos cursados y Calificación Final >= 7**). Quienes desaprobaron o estuvieron ausentes quedan automáticamente bloqueados para certificación.
- **Congelamiento Inmutable (`🔒`) e Impresión Única:** en el instante en que la **Dirección de Títulos** aprueba un certificado, las calificaciones y datos personales del alumno quedan **congelados e inmutables**, y el certificado se habilita para **una única impresión oficial** en la escuela.

### 2.3. Numeración Oficial Única e Irrepetible y Seguridad Antiduplicación
- Cada certificado aprobado recibe automáticamente una clave oficial con estructura: `AÑO_IMPRESIÓN-CUE-SIGUIENTE_NÚMERO` *(Ejemplo: `2026-380060600-00001`)*.
- **Ningún número se repite jamás bajo ninguna circunstancia:** si un egresado extravía su certificado y solicita un **Duplicado**, el Administrativo inicia el pedido hacia Dirección de Títulos y, al autorizarse, el sistema emite un **Nuevo Título con el siguiente número correlativo único**, conservando en el historial el número anterior y mostrando en la validación por **Código QR** la leyenda oficial de **`EJEMPLAR DUPLICADO`**.

### 2.4. Sobriedad Institucional e Impresión 100% Blanco y Negro
- Mientras la interfaz web luce la identidad institucional oficial del **Ministerio de Educación de Jujuy (`educacion.jujuy.gob.ar`)**, **todos los documentos oficiales imprimibles** (RAC, Acta de Examen, Certificado Oficial con QR, Planilla de Nómina de Egresados, Nota de Elevación y Nota de Retiro de Cartones) se imprimen **100% en blanco y negro puro (`#000000` sobre `#ffffff`)**, garantizando máxima legibilidad en cualquier impresora láser o fotocopiadora escolar y ahorro de insumos.

---

## 3. Manuales de Usuario por Rol (Guía Completa de Funciones)

Dentro del sistema, cada usuario cuenta en la barra superior con el botón **`📖 Manual (<Su Rol>)`**, que abre exclusivamente el manual ilustrado de su perfil con opción de descarga en PDF a color (manteniendo el color en los manuales).

### 3.1. Rol `Administrativo` (Escuelas Profesionales y CFP)
1. **Crear Curso o Importar Viejo Excel (`📥 Importar Viejo Excel`):**
   - Crea un curso desde cero o sube directamente el archivo `.xlsm` / `.xlsx` histórico. El sistema extrae automáticamente portada, resoluciones, módulos de 1° y 2° cuatrimestre, nómina de alumnos y acta de examen.
   - Con **`✏️ Editar Datos del Curso / Resoluciones`** actualiza fechas de cuatrimestres, docente, horas cátedra o números de resolución; con **`✏️`** al lado de cada alumno corrige nombre, DNI, fecha o lugar de nacimiento.
2. **Cargar el Registro Anual de Calificaciones (RAC) y el Acta de Examen:**
   - Ingresa calificaciones de `1` a `10` o `AUS` por módulo y selecciona con qué estudios acredita cada estudiante (`Primaria Completa`, `Secundaria Completa`, `CB Completo`, `Superior Completa`).
   - En **`Acta de Examen`**, carga el Tribunal Examinador (Presidente, Vocal 1°, Vocal 2°, Libro, Folio y Fecha) y las notas **Teórica** y **Práctica**.
3. **Subir la Documentación en la Pestaña `Legajo del Alumno (DNI / Partida / Título)`:**
   - Cuenta con **una pestaña individual por cada alumno** donde sube desde la PC o el celular:
     1. **🪪 Foto del DNI** (JPG, PNG o PDF).
     2. **📜 Partida de Nacimiento**.
     3. **🎓 Título Primario, Secundario o Superior** (seleccionando el nivel correspondiente).
4. **Solicitar Certificados y Enviar a Dirección de Títulos (`📤 Solicitar Certificado`):**
   - En **`Circuito de Certificados`**, en el **`RAC`** y en **`Legajo`**, dispone del botón destacado **`📤 Solicitar Certificado`** (individual) y del recuadro superior **`📤 Solicitar Todos los Certificados Aprobados (N)`** para enviarlos en un clic a la bandeja de Dirección de Títulos.
5. **Impresión Única, Nota de Elevación y Pedido Sutil de Duplicado:**
   - Una vez aprobado por Títulos, imprime el **Certificado Oficial con QR** por única vez (luego queda bloqueado `🔒`).
   - Cuando todos los egresados del espacio formativo tienen su certificado listo, genera la **`📝 Nota de Elevación (Firma Director/a)`** para acompañar la entrega en soporte papel ante Dirección de Títulos.
   - Si en el futuro un egresado necesita un duplicado, dispone del botón discreto **`Pedir Duplicado`** en la fila del alumno aprobado.

### 3.2. Rol `Directivo` (Director/a de Escuela Profesional o CFP)
1. **Visualización Completa sin Riesgo de Alteración (100% Solo Lectura):**
   - Puede abrir **todos los cursos de su escuela**, recorrer el **RAC** completo, el **Acta de Examen**, el **Legajo Digital de cada alumno**, la vista de **todos los Certificados**, la **Nómina de Egresados** y el **Circuito de Certificados**, sin poder modificar accidentalmente ningún registro.
2. **Impresión Oficial y Notas Institucionales:**
   - Está habilitado para realizar la **impresión única del Certificado Oficial** aprobado, imprimir el RAC, el Acta, la Nómina de Egresados y generar la **`📝 Nota de Elevación (Firma Director/a)`**.
3. **Dashboard de Estadísticas Exclusivo de su Escuela (`📊 Dashboard de Estadísticas`):**
   - Accede a los indicadores en tiempo real de su propio establecimiento.

### 3.3. Rol `Dirección de Títulos` (`titulos`)
1. **Bandeja Centralizada de Entrada:**
   - Recibe en tiempo real todas las solicitudes de certificados originales y duplicados de todas las Escuelas Profesionales y CFP de la provincia.
2. **Control en Doble Pantalla (`🖥️ Controlar RAC + Legajo`):**
   - Esta funcionalidad fue diseñada específicamente para optimizar el trabajo diario de los agentes revisores de la **Dirección de Títulos**, evitando que tengan que abrir y cerrar múltiples pestañas o descargar archivos uno por uno a su computadora para compararlos con la planilla de notas.
   - Al presionar el botón **`🖥️ Controlar RAC + Legajo`** desde la Bandeja de Entrada de Títulos, desde el RAC o desde el Circuito de Certificados, el sistema despliega una estación de control dividida en **dos pantallas sincronizadas**:
     - **📋 Pantalla 1 (Mitad Izquierda — El Sistema con el RAC y el Certificado):**
       - **Ficha de Cotejo Rápido de Datos Personales y Académicos:** presenta en un cuadro destacado con tipografía de alta legibilidad los datos exactos cargados por la escuela en el RAC: **Apellido y Nombres completos**, **Tipo y N° de Documento (DNI)**, **Fecha de Nacimiento**, **Lugar de Nacimiento (Provincia y País)**, **Estudios que acredita (Primaria Completa, Secundaria Completa, Ciclo Básico o Superior)**, **Establecimiento y CUE**, **Oferta Formativa**, **Calificación Final**, **Libro de Actas N°**, **Folio N°** y **Fecha de Egreso**.
       - **Tabla de Calificaciones por Módulo y RAC Completo del Curso:** debajo de la ficha personal se listan todas las notas de los módulos cursados por ese estudiante y la planilla completa del **Registro Anual de Calificaciones (RAC)** del curso. El revisor de Títulos puede hacer clic sobre cualquier otro alumno de la tabla del RAC (o elegirlo en el selector desplegable superior) y ambas pantallas se actualizan al instante con los datos y archivos del nuevo estudiante sin salir del visor.
       - **Conmutador instantáneo a Vista del Certificado (`📜 Vista del Certificado`):** con un solo botón en la esquina superior de la Pantalla 1, el agente puede alternar entre la planilla del RAC y el diseño oficial exacto del Certificado con su Código QR para verificar cómo quedará impreso.
     - **📎 Pantalla 2 (Mitad Derecha — Archivos Digitales del Legajo del Alumno):**
       - Muestra en simultáneo las imágenes o documentos PDF subidos por el Administrativo de la escuela en la pestaña del alumno:
         1. **🪪 1. Foto / Copia del DNI** (frente/dorso para verificar ortografía de apellidos, nombres y número de documento).
         2. **📜 2. Partida / Certificado de Nacimiento** (para cotejar fecha exacta y provincia/país de nacimiento).
         3. **🎓 3. Título o Certificado de Estudios Base (Primario, Secundario o Superior)** (para comprobar que el alumno cumple con el referencial de ingreso y el campo *"Acredita con"*).
       - Incluye filtros rápidos (**`Ver los 3 Juntos`**, **`🪪 1. DNI`**, **`📜 2. Partida Nac.`**, **`🎓 3. Título`**), zoom de pantalla completa (`🔍 Ampliar`) y descarga directa (`💾 Descargar`).
     - **🪟 Modo de Doble Monitor / Segunda Ventana Independiente (`🪟 Abrir Archivos en 2° Ventana / Monitor`):**
       - Si el puesto de trabajo de la Dirección de Títulos cuenta con **dos monitores** (o si el revisor prefiere dividir dos ventanas independientes en Windows), al pulsar **`🪟 Abrir Archivos en 2° Ventana / Monitor`** el sistema abre una ventana dedicada exclusivamente con el DNI, la Partida de Nacimiento y el Título del alumno. De esta manera, el agente puede arrastrar esa ventana al segundo monitor y dejar el sistema con el RAC a pantalla completa en el monitor principal.
     - **Resolución Directa sin Salir de la Doble Pantalla:**
       - En la misma barra superior del visor de Doble Pantalla, el agente de Títulos dispone de los botones **`✅ Aprobar Certificado Oficial`** y **`⚠️ Observar / Devolver a Escuela`**, completando todo el control documental y académico desde una única pantalla.
3. **Aprobación Oficial, Observación con Motivo y Auditoría (`🕒 Historial`):**
   - Presiona **`✅ Aprobar Certificado Oficial`** (individualmente o en lote) o **`⚠️ Observar`** indicando el motivo obligatorio.
4. **Acta / Nota de Entrega y Retiro de Cartones Firmados (`📋 Nota de Retiro de Certificados`):**
   - Genera e imprime el **Acta de Entrega y Retiro** con el listado de egresados, su **N° Único de Certificado** y los bloques de firma para quien entrega en Títulos y el Director/a o Administrativo/a que retira.

### 3.4. Rol `Directora de Títulos`
- Supervisa la bandeja provincial de solicitudes, el historial de auditoría (`🕒 Historial`), las Notas de Retiro por espacio curricular y el **Dashboard Provincial de Estadísticas** en modo consulta ejecutiva.

### 3.5. Rol `Dirección DETP` (Coordinación Área Pedagógica / Nivel Central)
- Accede a todos los cursos y documentos de los 36 establecimientos de FP de Jujuy, al **Dashboard Provincial de Estadísticas** con exportación CSV/PDF, a la **Administración de Usuarios (`👤 Usuarios`)** y a la **Copia de Seguridad Completa (`💾 Copia de Seguridad`)**.

---

## 4. Cómo Cambia la Vida: El Impacto Humano e Institucional

1. **Al Administrativo y al Directivo de cada Escuela:**
   - **Fin de la doble y triple carga:** el dato se carga una sola vez y alimenta el RAC, el Acta, la Nómina y el Certificado sin errores de transcripción.
   - **Revisión a distancia sin viajes innecesarios desde el interior:** una escuela de La Quiaca, Abra Pampa, Tilcara, Susques, El Aguilar, Yuto o Libertador valida el **RAC + Legajo Digital (DNI, Partida y Título)** en línea con Dirección de Títulos antes de imprimir el cartón definitivo.
2. **Al Equipo de la Dirección de Títulos:**
   - **Control cómodo y preciso en Doble Pantalla:** coteja en simultáneo los datos del RAC contra las imágenes nítidas del DNI, la Partida de Nacimiento y el Título Base del alumno, con numeración correlativa automática e irrepetible.
3. **Al Estudiante y Egresado de Formación Profesional:**
   - **Entrega mucho más rápida de su Certificado Oficial con Código QR:** quien aprende un oficio puede salir a trabajar y acreditar su formación ante cualquier empleador con validación pública instantánea desde el celular.
4. **A la Gestión Educativa Provincial (DETP y Secretaría de Gestión Educativa):**
   - **Decisiones basadas en datos reales y al día** mediante el Dashboard Provincial en tiempo real.
