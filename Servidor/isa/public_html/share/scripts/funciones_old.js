<!--
<!--  Genera Area de Texto HTML
<!--

_editor_url = "/share/scripts/htmlarea/";                     // URL to htmlarea files
var win_ie_ver = parseFloat(navigator.appVersion.split("MSIE")[1]);
if (navigator.userAgent.indexOf('Mac')        >= 0) { win_ie_ver = 0; }
if (navigator.userAgent.indexOf('Windows CE') >= 0) { win_ie_ver = 0; }
if (navigator.userAgent.indexOf('Opera')      >= 0) { win_ie_ver = 0; }
if (win_ie_ver >= 5.5) {
  document.write('<scr' + 'ipt src="' +_editor_url+ 'editor.js"');
  document.write(' language="Javascript1.2"></scr' + 'ipt>');  
} else { document.write('<scr'+'ipt>function editor_generate() { return false; }</scr'+'ipt>'); }


<!--
<!--  Calendario PopUP
<!--
var controlfecha = '';
var today = new Date();
var day   = today.getDate();
var month = today.getMonth();
var year  = y2k(today.getYear());

function y2k(number)    { return (number < 1000) ? number + 1900 : number; }

function padout(number) { return (number < 10) ? '0' + number : number; }

function restart() {
    document.all[controlfecha].value = '' + padout(day) + '/' + padout(month - 0 + 1) + '/' + year ;
    mywindow.close();
}

function abropopupfecha(controlaux) {
    controlfecha=controlaux;

    mywindow=open('/share/html/almanaquepopup.html','almanaque','resizable=no,width=350,height=270');
    mywindow.location.href = '/share/scripts/almanaquepopup.html';
    if (mywindow.opener == null) mywindow.opener = self;
}


<!--
<!--  Abre Nueva Ventana
<!--

function abroventana(codigo,alto,ancho,scroll) {

  if (scroll)
  	{features="location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no";}
  else
  	{features="location=no,toolbar=no,menubar=no,scrollbars=no,resizable=no";}

  w=ancho;
  h=alto;
  	
  if(screen.width)
   {
    var winl = (screen.width-w)/2;
    var wint = (screen.height-h)/2;
   }
  else
   {
    winl = 0;
    wint =0;
   }
  if (winl < 0) winl = 0;
  if (wint < 0) wint = 0;
  var settings = 'height=' + h + ',';
  settings += 'width=' + w + ',';
  settings += 'top=' + wint + ',';
  settings += 'left=' + winl + ',';
  settings += features;

  page=codigo;
  win = window.open(page,"_grafico",settings);
  win.window.focus();
}


function eliminaentidad(entidad, valor,url) { //v3.0
  confirmo=confirm("¿Desea ELIMINAR de "+entidad+": "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function cerrarentidad(entidad, valor,url) { //v3.0
  confirmo=confirm("¿Desea Cerrar  "+entidad+": "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function bajaentidad(entidad, valor,url) { //v3.0
  confirmo=confirm("¿Desea dar de Baja  "+entidad+": "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function confirmaurl(mensaje,url) { //v3.0
  confirmo=confirm(mensaje);
  if (confirmo)
   {
     win = window.open(url);
     win.window.focus();
   }
}

<!--
<!--  HelpPopUp PopUp
<!--
var control_cod_help_global = '';
var control_desc_help_global = '';
var cod_help_global = '';
var desc_help_global = '';

function restarthelp() {
    document.all[control_cod_help_global].value = cod_help_global;
    document.all[control_desc_help_global].innerHTML = desc_help_global;

    mywindow.close();
}

function AbroPopupHelpEntidad(entidad,controlcod,controldesc) {
    control_cod_help_global=controlcod;
    control_desc_help_global=controldesc;

    linkhelp='/cgi-bin/seg/seg_abmgen.cgi?entidad=' + entidad + '&tipo=popup&action=query';
    mywindow=open(linkhelp,'helpwindow','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=650,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}

function SeleccionoDelHelp(codigo, desc) 
{
    opener.cod_help_global = codigo + '';
    opener.desc_help_global = desc + '';
    opener.restarthelp();
    self.close;

}
//-->

function precalculodias(param_fecha_inicio, param_hora_inicio, param_dias_disponibles, param_horas_plan)
{
//Seteo algunas variables
		var una_hora=1000*60*60  //milisegundos necesarios para cubrir una hora
		var un_dia=una_hora*24   //horas necesarias para cubrir un día

// Inicializo Fecha de Cierre tomandola de los campos de texto del Form
// Separo dia, mes y año
		fecha_cierre_auxiliar=document.form1.fecha_cierre.value; //Tomo el valor del campo de texto con la fecha de cierre

	    fecha_cierre_partida = fecha_cierre_auxiliar.split("-")
		dia_cierre=fecha_cierre_partida[0];
		mes_cierre=fecha_cierre_partida[1] - 1; // En javascript los meses van de 0 a 11!
		anio_cierre=fecha_cierre_partida[2];

// Separo horas y minutos
		hora_cierre_auxiliar=document.form1.hora_cierre.value; //Tomo el valor del campo de texto con la hora de cierre

	    hora_cierre_partida = hora_cierre_auxiliar.split(":")

		hora_cierre=hora_cierre_partida[0];
		minutos_cierre=hora_cierre_partida[1];

//
// Valido lo ingresado
//
		if ((dia_cierre == null) || (dia_cierre == 'undefined'))
			{
				alert('Debe ingresar el dia de cierre\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if ((dia_cierre < 1) || (dia_cierre > 31))
			{
				alert('El mes ingresado es inválido\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if ((mes_cierre == null) || (mes_cierre == 'undefined'))
			{
				alert('Debe ingresar el mes de cierre\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if ((mes_cierre < 0) || (mes_cierre > 11))
			{
				alert('El mes ingresado es inválido\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if ((anio_cierre == null) || (anio_cierre == 'undefined'))
			{
				alert('Debe ingresar el año de cierre\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if (anio_cierre <= 1970)
			{
				alert('El año ingresado es inválido\nUtilice el formato dd-mm-aaaa');
				return FALSE;
			}

		if ((hora_cierre == null) || (hora_cierre == 'undefined'))
			{
				alert('Debe ingresar la hora de cierre\nUtilice el formato hh:mm');
				return FALSE;
			}

		if ((hora_cierre < 0) || (hora_cierre > 24))
			{
				alert('La hora ingresada es inválida\nUtilice el formato hh:mm');
				return FALSE;
			}

		if ((minutos_cierre == null) || (minutos_cierre == 'undefined'))
			{
				alert('Debe ingresar los minutos de la hora de cierre\nUtilice el formato hh:mm');
				return FALSE;
			}

		if ((minutos_cierre < 0) || (minutos_cierre > 60))
			{
				alert('Los minutos ingresados son inválidos\nUtilice el formato hh:mm');
				return FALSE;
			}

//
// Creo objeto fecha de cierre
//
		var obj_fecha_cierre = new Date(anio_cierre, mes_cierre, dia_cierre, hora_cierre, minutos_cierre)

//
// Sigo validando
//
		  if(anio_cierre != obj_fecha_cierre.getFullYear())
			  {
					alert('La fecha ingresada es inválida\nUtilice el formato dd-mm-aaaa');
					return FALSE;
			  }
	
		  if(mes_cierre != obj_fecha_cierre.getMonth())
			  {
					alert('La fecha ingresada es inválida\nUtilice el formato dd-mm-aaaa');
					return FALSE;
			  }
	
		  if(dia_cierre != obj_fecha_cierre.getDate())
			  {
					alert('La fecha ingresada es inválida\nUtilice el formato dd-mm-aaaa');
					return FALSE;
			  }


// Inicializo Fecha de Inicio tomándola de los parámetros recibidos
// Separo dia, mes y año

		fecha_inicio_auxiliar=param_fecha_inicio;
	    fecha_inicio_partida = fecha_inicio_auxiliar.split("-")
		dia_inicio=fecha_inicio_partida[0];
		mes_inicio=fecha_inicio_partida[1] - 1;
		anio_inicio=fecha_inicio_partida[2];

// Separo horas y minutos
		hora_inicio_auxiliar=param_hora_inicio;

	    hora_inicio_partida = hora_inicio_auxiliar.split(":")

		hora_inicio=hora_inicio_partida[0];
		minutos_inicio=hora_inicio_partida[1];

// Creo objeto fecha de inicio
		obj_fecha_inicio = new Date(anio_inicio, mes_inicio, dia_inicio, hora_inicio, minutos_inicio)

// Calcula los días reales consumidos por diferencia de fechas y, con base en los días que quedaban
		var diferencia_real=(obj_fecha_cierre.getTime()-obj_fecha_inicio.getTime())/(un_dia);

//
// Mas Validaciones
//
		if (diferencia_real <= 0)
			{
				alert('La fecha y la hora de cierre deben ser mayores a la fecha y hora de inicio del servicio');
				return FALSE;
			}

	//
	// Calcula los días reales consumidos por diferencia de fechas y, con base en los días que quedaban
 	// determina los días consumidos y los días extras.
	//
	
		var dias_diferencia=Math.ceil(diferencia_real)

		if (dias_diferencia > param_dias_disponibles)
			{
				document.form1.dias_consumidos.value=param_dias_disponibles; //Asigna el valor en el campo del form
				document.form1.dias_extras.value=dias_diferencia - param_dias_disponibles; //Asigna el valor en el campo del form
			}
		else
			{
				document.form1.dias_consumidos.value=dias_diferencia; //Asigna el valor en el campo del form
				document.form1.dias_extras.value=0; //Asigna el valor en el campo del form
			}


	//
	// Calcula si hay horas extras
	//
	
		var horas_restantes_real=(diferencia_real - dias_diferencia + 1) * 24;

		var horas_diferencia=Math.round(horas_restantes_real - param_horas_plan); // Redondeo

document.form1.horas_extras.value=horas_diferencia;


//		if (horas_diferencia > 0)
//			{document.form1.horas_extras.value=horas_diferencia;}
//		else
//			{document.form1.horas_extras.value=0;}

}
//-->

