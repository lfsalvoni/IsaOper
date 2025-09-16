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
<!--  Abre Nueva Ventana
<!--

function abroventana(codigo,alto,ancho,scroll) {

  if (scroll == null)
	{scroll = 1;}
	
  if (ancho == null)
  	{ancho = 700;}

  if (alto== null)
  	{alto = 500;}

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
     location.href = url;  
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

function AbroPopupViewEntidad(entidad,valorclave) {
    linkhelp='/cgi-bin/seg/seg_abmgen.cgi?entidad=' + entidad + '&tipo=popupview&valorclave='  + valorclave;
    mywindow=open(linkhelp,'helpwindow','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=650,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}

function AbroPopupView(entidad,valorclave){
	linkhelp='/cgi-bin/ope/ope_buques.cgi?action=view_buque_popup&tipo=popup&id_buque=' + valorclave;
	mywindow=open(linkhelp, 'helpwindow', 'location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=650,height=500');
	mywindow.location.href = linkhelp;

	if (mywindow.opener == null) mywindow.opener = self;
	mywindow.window.focus();
} 

//funcion para abrir popup para agregar un nuevo buque LFS
function AbroPopupAddBuque(){
	linkadd='/cgi-bin/ope/ope_buques.cgi?action=alta&tipo=popup&vienede=cotizacion';
	mywindow=open(linkadd, 'helpwindow', 'location=center,toolbar=no,menubar=no,scrollbars=yes,resizable=yes,width=600,height=580');
	mywindow.location.href = linkadd;

	if (mywindow.opener == null) mywindow.opener = self;
	mywindow.window.focus();
} 

//funcion para updetear el combo de buque despues de agregar un nuevo registro LFS
function updateComboBuque(codigo, desc){
	
	$('#buque').append(new Option(desc, codigo));
	document.querySelector('#buque [value="' + codigo + '"]').selected = true;	

	$("#buscador_buque").val(desc);


} 


//funcion para updetear el combo de buque despues de agregar un nuevo registro LFS
function mostrarCheckPendientes(){
	if ($("#tipolistado").val() == 'MOV'){
		$("#pendientes" ).show();
	}else{
		$("#pendientes" ).hide();
	}
}

function AbroPopupAddBuquebk(){
	
    $("#abm_buque").load('/cgi-bin/ope/ope_buques.cgi?action=alta&tipo=popup');
	

	$("#abm_buque").dialog('open');
} 


function SeleccionoDelHelp(codigo, desc) 
{
    opener.cod_help_global = codigo + '';
    opener.desc_help_global = desc + '';
    opener.restarthelp();
    self.close;

}

function AbroPopupHelpConlink(entidad,controlcod,controldesc, vlink) {
    control_cod_help_global			=	controlcod;
    control_desc_help_global		=	controldesc;
	

    linkhelp=vlink ;
    mywindow=open(linkhelp,'helpwindow','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=950,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}

<!--
<!--  Movimientos - Containers PopUp PopUp
<!--
var control_cod_cont_global 		= '';
var control_desc_cont_global 		= '';
var control_depot_cont_global 		= '';
var control_valuereal_cont_global 	= '';
var control_valueusd_cont_global 	= '';
var control_remarks_cont_global 	= '';
var cod_cont_global 		= '';
var desc_cont_global 		= '';
var depot_cont_global 		= '';
var valuereal_cont_global 	= '';
var valueusd_cont_global 	= '';
var remarks_cont_global 	= '';

function restarthelpMovimientos() {
    document.all[control_cod_cont_global].value 			= cod_cont_global;
    document.all[control_desc_cont_global].innerHTML 		= desc_cont_global;
	document.all[control_depot_cont_global].value 			= depot_cont_global;
	document.all[control_valuereal_cont_global].value 		= valuereal_cont_global;
	document.all[control_valueusd_cont_global].value 		= valueusd_cont_global;
	document.all[control_remarks_cont_global].value 		= remarks_cont_global;
    mywindow.close();
}

function SeleccionoDelHelpMovimientos(codigo, desc, depot, valuereal, valueusd, remarks) 
{
    opener.cod_cont_global 			= codigo + '';
    opener.desc_cont_global 		= desc + '';
	opener.depot_cont_global		= depot + '';
	opener.valuereal_cont_global	= valuereal + '';
	opener.valueusd_cont_global		= valueusd + '';
	opener.remarks_cont_global		= remarks + '';
    opener.restarthelpMovimientos();
    self.close;

}

<!--
<!--  HelpPopUp Con link
<!--
function AbroPopupMovimientosConlink(entidad,controlcod,controldesc, controldepot, controlvaluereal, controlvalueusd, controlremarks, vlink) {
    control_cod_cont_global			=	controlcod;
    control_desc_cont_global		=	controldesc;
	control_depot_cont_global		= 	controldepot;
	control_valuereal_cont_global	= 	controlvaluereal;
	control_valueusd_cont_global	= 	controlvalueusd;
	control_remarks_cont_global		= 	controlremarks;

    linkhelp=vlink ;
    mywindow=open(linkhelp,'helpwindow','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=950,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}


function valido_campo(Tipo, ObjFormulario, formato, nulos) 
{
 	var campo = document.getElementById(ObjFormulario);
 	var valor = campo.value;

	// Verifico si el campo está nulo
	if ((valor == null) || (valor == 'undefined') || (valor == ''))
		{
			if (nulos == 'N')
				{
					alert('El campo debe contener algún valor.');
					campo.focus()
					campo.select()
					return false;
				}
			else		 
				{return true;}
		}

	// Validaciones específicas para campos de Fecha
	if (Tipo == 'fecha')
		{
			valor = valor.replace(/\//g, '-');
		
			var fecha_partida = valor.split("-");
			
			var dia='';
			var mes='';
			var anio='';

			if (formato == '%Y-%m-%d')
				{
					dia=fecha_partida[2];
					mes=fecha_partida[1] - 1; // En javascript los meses van de 0 a 11!
					anio=fecha_partida[0];
				}
			else if (formato == '%m-%d-%y')
				{
					dia=fecha_partida[1];
					mes=fecha_partida[0] - 1; // En javascript los meses van de 0 a 11!
					anio=fecha_partida[2];
				}
			else
				{
					dia=fecha_partida[0];
					mes=fecha_partida[1] - 1; // En javascript los meses van de 0 a 11!
					anio=fecha_partida[2];
					//alert('fecha:' + dia + '-' + mes + '-' + anio);
				}

			//
			// Valido lo ingresado
			//
			if ((dia == null) || (dia == 'undefined'))
				{
					alert('El día ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			if ((dia < 1) || (dia > 31))
				{
					alert('El día ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			if ((mes == null) || (mes == 'undefined'))
				{
					alert('El mes ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			if ((mes < 0) || (mes > 11))
				{
					alert('El mes ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			if ((anio == null) || (anio == 'undefined'))
				{
					alert('El Año ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			if (anio <= 1900)
				{
					alert('El Año ingresado es inválido.');
					campo.focus()
					campo.select()
					return false;
				}
		
			//
			// Creo objeto fecha de cierre
			//
			var obj_fecha = new Date(anio, mes, dia)
		
			//
			// Sigo validando
			//
			if(anio != obj_fecha.getFullYear())
				  {
					alert('La fecha ingresada es inválida.');
					campo.focus()
					campo.select()
					return false;
				  }
			
			if(mes != obj_fecha.getMonth())
				  {
					alert('La fecha ingresada es inválida.');
					campo.focus()
					campo.select()
					return false;
				  }
			//if(dia != obj_fecha.getDate())
			//	  {
			//		alert('La fecha ingresada es inválida.');
			//		campo.focus()
			//		campo.select()
			//		return false;
			//	  }
		}
	else if (Tipo == 'numero')
		{
			// Comienzo Validaciones para números
			var expresion='';
			var error='';
			if ($formato = 'naturalcero')
				{
					
					// Verifico que solo contenga número (cero incluido).
					var expresion=/^\d*$/;
										
					var error = 'El campo solo permite números enteros.';
				}
			if ($formato = 'decimal')
				{
					// Verifico que solo contenga número (cero incluido).
					var expresion=/^\d*[,.]?\d*$/;
															
					var error = 'El campo solo permite números decimales.';
				}
			if ($formato = 'decimal_negpos')
				{
					// Verifico que solo contenga número (cero incluido).
					var expresion=/^-?\d*[,.]?\d*$/;
					//^-?[0-9]+([,\.][0-9]*)?$/
					//^-?\d+(\.\d+)?$/
										
					var error = 'El campo solo permite números decimales.';
				}	
				
			if (valor.search(expresion)==-1) 
				{
					alert(error);
					campo.focus()
					campo.select()
					return false;
				}			
		}
		else if ( Tipo == 'nro_ext_operacion')
		{
			
			var len_ope = valor.length;
			if (len_ope < 6)
			{
				alert('La operacion debe tener 6 caracteres');
				campo.focus()
				campo.select()
				return false;
			}	
		}
		else if (Tipo == 'ncomp')
		{
			// Comienzo Validaciones para comprobantes de compra.
			var letra = valor.substring(0,1);
						
			var expresion='';
			var error='';
			
			if ( valor != "--AUTO--")
			{
				if(letra.charCodeAt(0)  < 'A'.charCodeAt(0) || letra.charCodeAt(0) > 'Z'.charCodeAt(0) )
				{
					alert('El primer caracter debe ser una letra');
					campo.focus()
					campo.select()
					return false;
				}
				var nro_comprob = valor.substring(1,14);
				var pto_vta = valor.substring(1,6);
				var npto_vta = pto_vta * 1;
					 
				// Verifico que el punto de venta solo contenta numeros contenga número (cero incluido).
				var expresion=/^\d*$/;
				error = 'El nro de comprobante debe ser numérico.';
			
				if (nro_comprob.search(expresion)==-1) 
					{
						alert(error);
						campo.focus()
						campo.select()
						return false;
					}	
				
				if 	( npto_vta < 1 || npto_vta > 99998 )
				{	
					error = "El punto de venta debe estar entre el 00001 y el 99998";
					alert(error);
					campo.focus()
					campo.select()
					return false;
				}
			
			}		
		}
	return true;
}




/* Legacy de Intranet Anterior */

function elimina(valor,url) { //v3.0
  confirmo=confirm("¿Confirma que desea ELIMINAR "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function reclama(valor,url) { //v3.0
  confirmo=confirm("¿Confirma que desea RECLAMAR "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function reclama_delete(valor,url) { //v3.0
  confirmo=confirm("¿Confirma que desea cancelar el reclamo de "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}

function desaprobar(valor,url) { //v3.0
  confirmo=confirm("¿Confirma que desea DESAPROBAR "+valor+" ?");
  if (confirmo)
   {
     location.href = url;  
   }
}


function seleccioneprimero() { //v3.0
  alert("Previamente debe realizar una selección");
}
function advertencia_reclamos() { //v3.0
  alert("Los reclamos sólo pueden quitarse desde el módulo de aprobaciones.");
}

<!--
<!--  Articulo PopUp
<!--
var controlcod_articulo = '';
var controldesc_articulo = '';
var controlprecio_articulo = '';
var controlcosto_articulo = '';

function restart() {
    document.all[controlcod_articulo].value = cod_articulo;
    document.all[controldesc_articulo].innerHTML = desc_articulo;
    document.all[controlprecio_articulo].value = precio_articulo;
    document.all[controlcosto_articulo].value = costo_articulo;

    mywindow.close();
}

function abropopuparticulo(moneda,controlcod,controldesc,controlprecio,controlcosto) {
    controlcod_articulo=controlcod;
    controldesc_articulo=controldesc;
    controlprecio_articulo=controlprecio;
    controlcosto_articulo=controlcosto;

    linkhelp='/cgi-bin/sho/sho_helparticulo.cgi?moneda=' + moneda;
    mywindow=open(linkhelp,'helparticulo','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=650,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}

function abropopuparticulocosto(controlcod,controldesc,controlprecio,controlcosto) {
    controlcod_articulo=controlcod;
    controldesc_articulo=controldesc;
    controlprecio_articulo=controlprecio;
    controlcosto_articulo=controlprecio;

    linkhelp='/cgi-bin/sho/sho_helparticulo.cgi?tipo=costo';
    mywindow=open(linkhelp,'helparticulo','location=no,toolbar=no,menubar=no,scrollbars=yes,resizable=no,width=650,height=500');
    mywindow.location.href = linkhelp;

    if (mywindow.opener == null) mywindow.opener = self;
    mywindow.window.focus();
}


function checkAll(field){
    for (i = 0; i < field.length; i++)	
        field[i].checked = true ;
}

function uncheckAll(field){
    for (i = 0; i < field.length; i++)	
        field[i].checked = false ;
}

function checkAllByRow(cant_comprobantes){

	for (var i = 0; i <= cant_comprobantes; i++) {
	    var row = document.getElementById("selectcomp_tr" + i);
	    var fieldCB = document.getElementById("selectcomp_" + i);
		if (row.style.display != 'none')
		{
			fieldCB.checked = true;
		}
	}
}

function uncheckAllByRow(cant_comprobantes){
	for (var i = 0; i <= cant_comprobantes; i++) {
	    var row = document.getElementById("selectcomp_tr" + i);
	    var fieldCB = document.getElementById("selectcomp_" + i);
		if (row.style.display != 'none')
		{
			fieldCB.checked = false;
		}
	}
}

function SetPagoByRow(cant_comprobantes){

	
	for (var i = 0; i <= cant_comprobantes; i++) {
	    document.getElementById("selectcomp_" + i).value = 'P'
	}
}

function SetNoPagoByRow(cant_comprobantes){
	for (var i = 0; i <= cant_comprobantes; i++) {
	    document.getElementById("selectcomp_" + i).value = 'N'
	}
}

function SetNoAnalizarByRow(cant_comprobantes){
	for (var i = 0; i <= cant_comprobantes; i++) {
	    document.getElementById("selectcomp_" + i).value = 'S'
	}
}

function SetLoteByRow(cant_comprobantes){
	
	for (var i = 0; i <= cant_comprobantes; i++) {
	    document.getElementById("selectlote_" + i).value = document.getElementById("cb_lotesgral").value;
	}
}

function ocultar(cant_comprobantes) {
	for (var i = 0; i <= cant_comprobantes; i++) {
	    var row = document.getElementById("selectcomp_tr" + i);
	   if (document.getElementById("selectcomp_" + i).checked == "1")
        {
			//alert("Chequeado: " + document.getElementById("selectcomp").checked);
			row.style.display = 'none';
		}	
     
   }
}

function mostrar(cant_comprobantes) {
	for (var i = 0; i <= cant_comprobantes; i++) {
	    var row = document.getElementById("selectcomp_tr" + i);
	   	row.style.display = '';
	}	
 
}

function mostrarRegistro(cant_comprobantes, valor) {
	for (var i = 0; i <= cant_comprobantes; i++) {
	
		var row  = document.getElementById("fila_" + i);
		alert( "FILA: " + row);
	    var campo = document.getElementById("estado_pago_" + i).innerHTML;
		alert("estado: " + campo );
		if (campo == valor)
		{
			row.style.display = '';
		}else {
			row.style.display = 'none';
		}	
	}	
 
}

function CheckContainer(id_container){


}
function moveArriba (listField) {
   if ( listField.length == -1) {  // If the list is empty
      alert("No hay valores a mover!");
   } else {
      var selected = listField.selectedIndex;
      if (selected == -1) {
         alert("Debe seleccionar algo para mover arriba!");
      } else {  // Something is selected 
         if ( listField.length == 0 ) {  // If there's only one in the list
            alert("Hay solo un elemento!\nEl mismo queda en su lugar.");
         } else {  // There's more than one in the list, rearrange the list order
            if ( selected == 0 ) {
               alert("El primer elemento no se puede mover arriba.");
            } else {
               // Get the text/value of the one directly above the hightlighted entry as
               // well as the highlighted entry; then flip them
			   while (selected>0)
				{
				   var moveText1 = listField[selected-1].text;
				   var moveText2 = listField[selected].text;
				   var moveValue1 = listField[selected-1].value;
				   var moveValue2 = listField[selected].value;
				   listField[selected].text = moveText1;
				   listField[selected].value = moveValue1;
				   listField[selected-1].text = moveText2;
				   listField[selected-1].value = moveValue2;
				   listField.selectedIndex = selected-1; // Select the one that was selected before
				   selected--;
				}
            }  // Ends the check for selecting one which can be moved
         }  // Ends the check for there only being one in the list to begin with
      }  // Ends the check for there being something selected
   }  // Ends the check for there being none in the list
}

function moveUpList(listField) {
   if ( listField.length == -1) {  // If the list is empty
      alert("No hay valores a mover!");
   } else {
      var selected = listField.selectedIndex;
      if (selected == -1) {
         alert("Debe seleccionar algo para mover!");
      } else {  // Something is selected 
         if ( listField.length == 0 ) {  // If there's only one in the list
            alert("There is only one entry!\nThe one entry will remain in place.");
         } else {  // There's more than one in the list, rearrange the list order
            if ( selected == 0 ) {
               alert("El primer elemento no se puede mover arriba.");
            } else {
               // Get the text/value of the one directly above the hightlighted entry as
               // well as the highlighted entry; then flip them
               var moveText1 = listField[selected-1].text;
               var moveText2 = listField[selected].text;
               var moveValue1 = listField[selected-1].value;
               var moveValue2 = listField[selected].value;
               listField[selected].text = moveText1;
               listField[selected].value = moveValue1;
               listField[selected-1].text = moveText2;
               listField[selected-1].value = moveValue2;
               listField.selectedIndex = selected-1; // Select the one that was selected before
            }  // Ends the check for selecting one which can be moved
         }  // Ends the check for there only being one in the list to begin with
      }  // Ends the check for there being something selected
   }  // Ends the check for there being none in the list
}
 
function moveDownList(listField) {
   if ( listField.length == -1) {  // If the list is empty
      alert("No hay valores a mover!");
   } else {
      var selected = listField.selectedIndex;
      if (selected == -1) {
         alert("Debe seleccionar un elemento a mover!");
      } else {  // Something is selected 
         if ( listField.length == 0 ) {  // If there's only one in the list
            alert("There is only one entry!\nThe one entry will remain in place.");
         } else {  // There's more than one in the list, rearrange the list order
            if ( selected == listField.length-1 ) {
               alert("El último elemento no se puede mover!.");
            } else {
               // Get the text/value of the one directly below the hightlighted entry as
               // well as the highlighted entry; then flip them
               var moveText1 = listField[selected+1].text;
               var moveText2 = listField[selected].text;
               var moveValue1 = listField[selected+1].value;
               var moveValue2 = listField[selected].value;
               listField[selected].text = moveText1;
               listField[selected].value = moveValue1;
               listField[selected+1].text = moveText2;
               listField[selected+1].value = moveValue2;
               listField.selectedIndex = selected+1; // Select the one that was selected before
            }  // Ends the check for selecting one which can be moved
         }  // Ends the check for there only being one in the list to begin with
      }  // Ends the check for there being something selected
   }  // Ends the check for there being none in the list
}
 
function moveAbajo(listField) {
   if ( listField.length == -1) {  // If the list is empty
      alert("No hay valores a mover!");
   } else {
      var selected = listField.selectedIndex;
      if (selected == -1) {
         alert("Debe seleccionar un elemento a mover!");
      } else {  // Something is selected 
         if ( listField.length == 0 ) {  // If there's only one in the list
            alert("Hay solo un elemento!\nEl mismo permanecerá en su lugar.");
         } else {  // There's more than one in the list, rearrange the list order
            if ( selected == listField.length-1 ) {
               alert("El último elemento no se puede mover!.");
            } else {
               // Get the text/value of the one directly below the hightlighted entry as
               // well as the highlighted entry; then flip them
			   while (selected<listField.length-1)
				{				
				   var moveText1 = listField[selected+1].text;
				   var moveText2 = listField[selected].text;
				   var moveValue1 = listField[selected+1].value;
				   var moveValue2 = listField[selected].value;
				   listField[selected].text = moveText1;
				   listField[selected].value = moveValue1;
				   listField[selected+1].text = moveText2;
				   listField[selected+1].value = moveValue2;
				   listField.selectedIndex = selected+1; // Select the one that was selected before
				   selected++;
				}
            }  // Ends the check for selecting one which can be moved
         }  // Ends the check for there only being one in the list to begin with
      }  // Ends the check for there being something selected
   }  // Ends the check for there being none in the list
}

function selectAllOptions(obj) {
	for (var i=0; i<obj.options.length; i++) {
		obj.options[i].selected = true;
		}
	}
//-->


//-->

