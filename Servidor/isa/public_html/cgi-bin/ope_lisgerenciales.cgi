#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Date::Simple('date','today','ymd');
use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::OpeListado;
use Ope::Operacion;
use Ope::ProveedorBuque;
use Ope::Sucursal;
use Ope::Cliente;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisgerenciales";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $id_puerto_input		= $param->getparam("puerto");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
	
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	my $mov_clie_flag = "N";
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisgerenciales);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== id_cotizacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_operacion'}	= $campoaux->gethtml();

			#==== Nro Operacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 $forminput->getfield('id_sucursal')
																						,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'cliente', 'lis_operaciones',
																						$usuario->getProperty('id_usuario'));

			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			my $v_combo_estados 	= &ArmoComboEstados('id_estado', $forminput->getfield('id_estado'));
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			my $v_combo_fecha		= &armocombofechas('cb_fecha',  $forminput->getfield('cb_fecha'));				
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'id_estado'}      = $v_combo_estados->gethtml('Y');
			$camposform->{'tipolistado'}    =  $v_combo_listado->gethtml('N', '', 'value', 'asc');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'cb_fecha'}  		= $v_combo_fecha->gethtml('Y');
			$camposform->{'script_campos'}  = &armoJavaScript;
			
			#==== fecha_desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value',$forminput->getfield('fecha_desde'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'}	= $campoaux->gethtml();
						#==== fecha_hasta 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value',$forminput->getfield('fecha_hasta'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisgerenciales . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		     $Std::Config::debugging_digikol->ShowOnDebug('Tipo Listado : ' . $forminput->getfield('tipolistado') . '  <br>');   
			 if ( ($forminput->getfield('tipolistado') ne 'RMVXCLI') and 
					($forminput->getfield('tipolistado') ne 'BQL')   and 
					($forminput->getfield('tipolistado') ne 'BCP')   and 
					($forminput->getfield('tipolistado') ne 'BLIQ')  and
					($forminput->getfield('tipolistado') ne 'FIN1')  and
					($forminput->getfield('tipolistado') ne 'NICO')  and
					($forminput->getfield('tipolistado') ne 'VIA')){
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);
			 }
            if ($forminput->getfield('tipolistado') eq "DET" ){
					# Listado DET - Resumen
					#		Nro. Operacion | Buque | Cliente | Fecha de Partida | Total Proformado | Total Ajustado | Cobrado de Clientes | Saldo | Porcentaje recibido |  Estado Actual
					#		Pagado a proveedores |  Facturado a  Clientes
					#
					my $resultado =&listoOperaciones($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'), $forminput->getfield('cb_fecha'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "BCP" ){
					# Listado BCP   - Buques con PRCs pendientes.
					#		Nro. Operacion | Buque | PRO | Proveedor
					#
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionBLIQ($forminput);					
					my $resultado =&listoOperacionesBCP($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'), $forminput->getfield('cb_fecha'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "BQL" ){
					# Listado BQL -  Buques a Liquidar - están en estado OC 
					#		Nro. Operacion | Buque | Operador| ETS | Q | Comments| Pending|Observaciones
					#
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionBQL($forminput);					
					my $resultado =&listoOperacionesBQL($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'), $forminput->getfield('cb_fecha'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			}elsif ($forminput->getfield('tipolistado') eq "BLIQ" ){
					# Listado BLIQ -  Buques Liquidados
					#		Nro. Operacion | Buque |  ETS | Fecha Submited | Diferencia
					#
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionBLIQ($forminput);	
					
					my $resultado =&listoOperacionesBLIQ($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'), $forminput->getfield('cb_fecha'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "ART" ){
					# Listado ITEMSxOPERACION - Articulos x Operación
					#		Articulo | Proformado |  Ajustado x preliquidacion | TOTAL | Facturado x proveedores | Diferencia
					#
					my $operacionaux = Ope::Operacion->new($conexionbd->conexion());
					if ( $forminput->getfield('id_operacion') eq '' and $forminput->getfield('nro_ext_operacion') eq '')
					{
						$pantalla= "Debe ingresar un nro de operación! Para ingresarlo <a target=_blank href=\"" . 
											$Ope::Config::cgilisgerenciales .  "\">Click Aquí</a>.";
					}else{	
						## consulto los items de la operacion
						my $id_ope = "";
						if ($forminput->getfield('id_operacion') )
						{
							
							$id_ope = $forminput->getfield('id_operacion');
							$operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $id_ope);
						} else {
							$operacionaux->getIdfromNroExterno($forminput->getfield('nro_ext_operacion'));
							$id_ope = $operacionaux->getProperty('id_operacion');
						}	
						my $queryst =" SELECT  * " ;
						$queryst.=" FROM ArticulosxOperacion(" . $id_ope . ") ";
						$queryst.=" ORDER BY desc_item, COD_ARTICU, tipo_item "; 
	
						$Std::Config::debugging_digikol->ShowOnDebug('Query Articulos : ' . $queryst . '  <br>');                             
						my $query		= Std::Query->new($conexionbd->conexion());
						$query->querymultiple($queryst);
						my $arregloartxope	= $query->getfilas();		   
						my $cantartxope		= $query->getcantfilas();
	
						my $resultado =&listoArticulosxOpe($arregloartxope, $cantartxope, $operacionaux, $forminput->getfield('salida'));	
						if ( $forminput->getfield('salida') eq 'EX')
							{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
						else	
							{$pantalla=$resultado;}
					}		
			} elsif ($forminput->getfield('tipolistado') eq "NICO" ){
					# Listado ITEMSxOPERACION - Articulos x Operación
					#		Articulo | Proformado |  Ajustado x preliquidacion | TOTAL | Facturado x proveedores | Diferencia
					#
					$Std::Config::debugging_digikol->ShowOnDebug('ope_lisgerenciales.cgi --> Reporte Nico control por operacion <br>');
					my $operacionaux = Ope::Operacion->new($conexionbd->conexion());
					if ( $forminput->getfield('id_operacion') eq '' and $forminput->getfield('nro_ext_operacion') eq '')
					{
						$pantalla= "Debe ingresar un nro de operación! Para ingresarlo <a target=_blank href=\"" . 
											$Ope::Config::cgilisgerenciales .  "\">Click Aquí</a>.";
					}else{	
						## consulto los items de la operacion
						my $id_ope = "";
						if ($forminput->getfield('id_operacion') )
						{
							
							$id_ope = $forminput->getfield('id_operacion');
							$operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $id_ope);
						} else {
							$operacionaux->getIdfromNroExterno($forminput->getfield('nro_ext_operacion'));
							$id_ope = $operacionaux->getProperty('id_operacion');
						}	
						my $queryst =" SELECT  * " ;
						$queryst.=" FROM ArticulosxOperacion(" . $id_ope . ") ";
						$queryst.=" ORDER BY desc_item, COD_ARTICU, tipo_item "; 
	
						$Std::Config::debugging_digikol->ShowOnDebug('Query Articulos : ' . $queryst . '  <br>');                             
						my $query		= Std::Query->new($conexionbd->conexion());
						$query->querymultiple($queryst);
						my $arregloartxope	= $query->getfilas();		   
						my $cantartxope		= $query->getcantfilas();
	
						my $resultado =&listoArticulosGralxOpe($arregloartxope, $cantartxope, $operacionaux, $forminput->getfield('salida'));	
						if ( $forminput->getfield('salida') eq 'EX')
							{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
						else	
							{$pantalla=$resultado;}
					}		
			}elsif ($forminput->getfield('tipolistado') eq "VIA" ){
					# Listado VIA -  Viajes
					#		Nro. Operacion | Buque |  Puerto | Entrada | Salida| Estado
					#
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionVIA($forminput);
					my $resultado =&listoOperacionesVIA($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			#} 
			## Por qué está comentado??	
			#elsif($forminput->getfield('tipolistado') eq "LIQ" )
				# Llamo al listado Liquidado
			#    {$pantalla = &listoOperacionesconliquidaciones($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));
			} elsif($forminput->getfield('tipolistado') eq "MOV" )
				# Llamo al listado de Movimientos
			    {
					print "Content-type: text/html\n\n";
				if ( $forminput->getfield('cliente') eq "" or $forminput->getfield('cliente') eq "0" )
					{$pantalla = &listoOperacionesMovimientos($arreglooperaciones, $cantoperaciones, $forminput);}
				else
					{	
						$mov_clie_flag = "Y";
						
						my $resultado =&listoOperacionesMovimientosPorCliente($arreglooperaciones, $cantoperaciones, $forminput);	
						if ( $forminput->getfield('salida') eq 'EX') {
						
							$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
						} else	{
							$pantalla=$resultado;
						}
					}	
				
			} elsif($forminput->getfield('tipolistado') eq "CLIEVO" ) {
					# Llamo al listado de Operaciones - Puertos
					my $resultado =&listoOperacionesPuertos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'), $forminput->getfield('cb_fecha'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif($forminput->getfield('tipolistado') eq "RMV" )
				# Llamo al listado Resumen de movimientos
			    {$pantalla = &listoOperacionesResumenMovimientos($arreglooperaciones, $cantoperaciones, $forminput);
			} elsif($forminput->getfield('tipolistado') eq "RMVXCLI" )
				# Llamo al listado de Resumen de Clientes
			    {$pantalla = &listoClientesResumenMovimientos($forminput);
			} elsif($forminput->getfield('tipolistado') eq "PRF" )
				# Llamo al listado de Profits
			    {$pantalla = &listoOperacionesProfits($arreglooperaciones, $cantoperaciones, $forminput);		
			} elsif($forminput->getfield('tipolistado') eq "FIN" )
				# Llamo al listado Financiero
			    {$pantalla = &listoOperacionesFinanciero($arreglooperaciones, $cantoperaciones, $forminput);
			} elsif($forminput->getfield('tipolistado') eq "FIN1" )
				# Llamo al listado Financiero 1
			    {
					if ( $forminput->getfield('nro_ext_operacion') eq '')
					{
						$pantalla= "Debe ingresar un nro de operación! Para ingresarlo <a target=_blank href=\"" . 
											$Ope::Config::cgilisgerenciales .  "\">Click Aquí</a>.";
					}else{	
						($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionFIN1($forminput);
						my $resultado =&listoOperacionesFinanciero1($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
						if ( $forminput->getfield('salida') eq 'EX')
							{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
						else	
							{$pantalla=$resultado;}		
					}			
			}elsif($forminput->getfield('tipolistado') eq "GAN" )
				# Llamo al listado de Ganancias
			    {	if ( $forminput->getfield('salida') ne 'EX')
					{
						$pantalla = &listoOperacionesGanancias($arreglooperaciones, $cantoperaciones, $forminput);		
					}else{
						$pantalla= "Ejecutar este mismo reporte pero con salida por pantalla. Gracias!!!<br>";
					}	
			}
			
			
	}		
	else
		{ $pantalla = "Acción Inválida";}
	

	if ($action eq "listar" and $forminput->getfield('salida') eq "EX" and  $forminput->getfield('tipolistado') ne "DET" 
														and $forminput->getfield('tipolistado') ne "MOV" 
														and $forminput->getfield('tipolistado') ne "CLIEVO"
														and $forminput->getfield('tipolistado') ne "BQL"
														and $forminput->getfield('tipolistado') ne "BLIQ"
														and $forminput->getfield('tipolistado') ne "BCP"
														and $forminput->getfield('tipolistado') ne "VIA"
														and $forminput->getfield('tipolistado') ne "ART"
														and $forminput->getfield('tipolistado') ne "NICO"
														and $forminput->getfield('tipolistado') ne "GAN"
														and $forminput->getfield('tipolistado') ne "FIN1"
														and $mov_clie_flag ne "Y"  ) {
	
	    print $pantalla ;

	 } else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Operaciones');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}
sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "BBQL";}
	
	my $combolistado= Std::ComboOpciones->new($tipolistado. "\" onChange=\"hideDate(this.options[this.options.selectedIndex].value)",$listado_selected);
	
	$combolistado->addopcion('DET'     ,'RESUMEN');
	$combolistado->addopcion('CLIEVO'  ,'PUERTOS');
	$combolistado->addopcion('BLIQ'    ,'BUQUES LIQUIDADOS');
	$combolistado->addopcion('BQL'     ,'BUQUES A LIQUIDAR');
	$combolistado->addopcion('FIN1'     ,'PROFITxOPERACION');
	$combolistado->addopcion('FIN'     ,'FINANCIERO');
	##$combolistado->addopcion('LIQ'     ,'LIQUIDADO');
	$combolistado->addopcion('MOV'     ,'MOVIMIENTOS');
	$combolistado->addopcion('RMV'     ,'RESUMEN_MOVS');
	$combolistado->addopcion('RMVXCLI' ,'RESUMEN_CLIENTES');
	##$combolistado->addopcion('PRF'     ,'PROFITS');
	$combolistado->addopcion('GAN'     ,'GANANCIAS');
	$combolistado->addopcion('BCP'     ,'BUQUES C/PENDINGS');
	$combolistado->addopcion('VIA'     ,'VIAJES');
	$combolistado->addopcion('ART'     ,'ITEMSxOPERACION');
	$combolistado->addopcion('NICO'     ,'CONTROL OPERACION');
		
	return $combolistado;

}


sub armoJavaScript{

	my $txt_java="";

	$txt_java .= "<SCRIPT>\n";
	$txt_java .= "  <!--\n";
	$txt_java .= "    function hideDate(x){\n";
#	$txt_java .= "      alert(x)\n";
	$txt_java .= "      if (x == 'BLIQ'){\n";
#	$txt_java .= "         alert('iguales a BLIQ')\n";
#	Fecha desde 
#	$txt_java .= "        var temp=document.lisgerenciales.fecha_desde\n";
#	$txt_java .= "        var newObject = document.createElement('input');\n";
#	$txt_java .= "                           newObject.type = 'text';\n";
#	$txt_java .= "        if(temp.size)      newObject.size = temp.size;\n";
#	$txt_java .= "        if(temp.value)     newObject.value = temp.value;\n";
#	$txt_java .= "        if(temp.name)      newObject.name = temp.name;\n";
#	$txt_java .= "        if(temp.maxlength) newObject.maxlength = temp.maxlength;\n";
#	$txt_java .= "        if(temp.onKeyUp)   newObject.onKeyUp = temp.onKeyUp;\n";
#	$txt_java .= "        if(temp.id)        newObject.id = temp.id;\n";
#	$txt_java .= "        if(temp.className) newObject.className = temp.className;\n";
#	$txt_java .= "        temp.parentNode.replaceChild(newObject,temp);\n";

#	Fecha desde
	$txt_java .= "        temp=document.lisgerenciales.fecha_desde\n";
	$txt_java .= "        temp.removeAttribute('disabled'); \n";
#	Fecha hasta
	$txt_java .= "        temp=document.lisgerenciales.fecha_hasta\n";
	$txt_java .= "        temp.removeAttribute('disabled'); \n";

#	$txt_java .= "        return newObject;\n";
#	Fecha hasta
	$txt_java .= "      } else {\n";
#	Fecha desde
	$txt_java .= "        temp=document.lisgerenciales.fecha_desde\n";
	$txt_java .= "        temp.setAttribute('disabled'); \n";
	$txt_java .= "        temp.setAttribute('value', ''); \n";
#	Fecha hasta
	$txt_java .= "        temp=document.lisgerenciales.fecha_hasta\n";
	$txt_java .= "        temp.setAttribute('disabled'); \n";
	$txt_java .= "        temp.setAttribute('value', ''); \n";

	$txt_java .= "      }\n";
	$txt_java .= "    }\n";
	$txt_java .= "  //-->\n";
	$txt_java .= "</SCRIPT> \n";	
	
	return $txt_java;

}

	
sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'  ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	$combosalida->addopcion('MA'  ,'MAIL');
	
	return $combosalida;
}

sub armocombofechas{
	my $salida     			= shift;
	my $salida_selected 	= shift;
	
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('','');
	$combosalida->addopcion('ANTES'   ,'Buques con fecha de partida vencida');
	$combosalida->addopcion('DESPUES'  ,'Buques con fecha de partida actual y futura');
	
	return $combosalida;
}

sub ImprimoListadoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $tipo_listado        = shift;
 
    my $txt_listado     = "";
    my $numero          = "";
    my $fecha_partida   = "";
    my $saldo           = 0;
    my $op_totales      = "";
    my $sep_campo		= "\t";
	my $sep_registro	= "\n";
	my $tot_proformado      = 0;
	my $tot_desc_inv_cotiz  = 0;
	my $tot_ajustado        = 0;
	my $tot_desc_inv_real   = 0;
	my $tot_fact_provee     = 0;
	my $importe_adelantado_tot = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_liquidado       = 0;
	my $tot_saldo           = 0;
	my $tot_pagado          = 0;
	my $tot_ncnd            = 0;
	
	
    $txt_listado    .= armoEncabezadoExcel($sep_campo, $sep_registro, $tipo_listado);
	$txt_listado    .= $sep_registro;
	
	for (my $x_operacion=0; $x_operacion<$cantoperaciones; $x_operacion++)
	 { 	
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operacion]{'id_operacion'});
		
		my $queryst = "";
        $queryst.=" SELECT  * ";
	    $queryst.=" FROM isa_totales_operaciones";
	    $queryst.=" WHERE 1=1 ";
	    $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	    my $query		= Std::Query->new($conexionbd->conexion());
		my $totales_opeaux	= $query->queryrecord($queryst);
		
	    $fecha_partida      = $operacionaux->getFechaPartida();
	        
	            
		$txt_listado	.= $operacionaux->getProperty('nro_ext_operacion')              . $sep_campo;
    	$txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_buque'}          . $sep_campo;
    	$txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_cliente'}        . $sep_campo;
    	$txt_listado	.= $fecha_partida                                               . $sep_campo;
    		
    	#Total Proformado
    		$tot_proformado = $tot_proformado + $totales_opeaux->{'tot_proformado'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_proformado'});
		    my $t_proform	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_proform                                   . $sep_campo;
    		
    		
    	#Total Ajustado
    		$tot_ajustado = $tot_ajustado + $totales_opeaux->{'tot_ajustado'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_ajustado'});
		    my $t_total_real	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_total_real                                . $sep_campo;
    		
    	#Total Facturas de proveedor
    		$tot_fact_provee = $tot_fact_provee + $totales_opeaux->{'tot_proveedores'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_proveedores'});
		    my $t_fact_provee	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_fact_provee                              . $sep_campo;
    		
    	#Total Pro-Prc
    		$importe_adelantado_tot = $importe_adelantado_tot + $totales_opeaux->{'tot_adel_prov'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_adel_prov'});
		    my $t_pro_prc	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_pro_prc                              . $sep_campo;
    		
    	#Total Adelantado Cliente
            $tot_adel_cli = $tot_adel_cli + $totales_opeaux->{'tot_adel_cli'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_adel_cli'});
    		my $adel_cli= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $adel_cli                                   . $sep_campo;
    		
   		#Total Pagado
    		$tot_pagado += $totales_opeaux->{'tot_ops'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_ops'});
    		my $t_pag= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_pag                                       . $sep_campo;
	            
       #Total Creditos/Debitos
    		$tot_ncnd += $totales_opeaux->{'tot_ncs'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_ncs'} );
    		my $t_ncnd= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_ncnd                                       . $sep_campo;

    		
    	#Total Saldo
    		
		##$saldo = $op_totales->{'total_real'} - $imp_adel_cli
    		$saldo = $totales_opeaux->{'tot_adel_cli'}  - $totales_opeaux->{'tot_proveedores'}
    		                        - $totales_opeaux->{'tot_adel_prov'};
    		$Std::Config::debugging_digikol->ShowOnDebug('Saldo: ' . $saldo . '  <br>');                         
            $tot_saldo= $tot_saldo + $saldo;
            $numero = Std::Numero->new($saldo);
    		my $t_saldo= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_saldo                                     . $sep_campo;
    		$txt_listado	.= $sep_registro;
        }
  
   	
   $txt_listado	.= $sep_registro;	
   
            $txt_listado	    .= 'TOTALES OPERACIONES '           . $sep_campo;
            $txt_listado	    .= ' '           . $sep_campo;  # Buque
            $txt_listado	    .= ' '           . $sep_campo;  # Cliente
            $txt_listado	    .= ' '           . $sep_campo;  # Fecha Partida
            # Total General Proformado
            $numero = Std::Numero->new($tot_proformado);
    		my $tg_proformado= $numero->FormatoNumero('MONEDA');
            $txt_listado	    .= $tg_proformado           . $sep_campo;
            
            #Total Ajustado
    		$numero = Std::Numero->new($tot_ajustado);
		    my $tg_total_real	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_total_real                                . $sep_campo;
    		
    		
    		#Total Facturas de proveedor
    		$numero = Std::Numero->new($tot_fact_provee);
		    my $tg_fact_provee	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_fact_provee                              . $sep_campo;
    		
    		#Total PRO-PRC
    		$numero = Std::Numero->new($importe_adelantado_tot);
		    my $tg_pro_prc	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_pro_prc                              . $sep_campo;
    		
    		#Total Adelantado Cliente
            $numero = Std::Numero->new($tot_adel_cli);
    		my $tg_adel_cli= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_adel_cli                                   . $sep_campo;
    		
    		
    		#Total Pagado
            $numero = Std::Numero->new($tot_pagado);
    		my $tg_pag= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_pag                                       . $sep_campo;

    		#Total Creditos / Debitos
            $numero       = Std::Numero->new($tot_ncnd);
    		my $tg_ncnd   = $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_ncnd                                       . $sep_campo;

    		   		
    		#Total Saldo
    		$numero = Std::Numero->new($tot_saldo);
    		my $tg_saldo= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_saldo                                     . $sep_campo;
    		
       return $txt_listado;
}

sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "OPERACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	$txt_encabezado .= "Fecha Partida"	        	. $p_sep_campo ;
	$txt_encabezado .= "Total Proformado"	        . $p_sep_campo ;
	$txt_encabezado .= "Total Ajustado"	        	. $p_sep_campo ;
	$txt_encabezado .= "Facturas de Proveedores"	. $p_sep_campo ;
	$txt_encabezado .= "PRO-PRC"                	. $p_sep_campo ;
	$txt_encabezado .= "Adelanto de Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Pagos Realizados"     	    . $p_sep_campo ;
	$txt_encabezado .= "N/Cs"            	       	. $p_sep_campo ;
	$txt_encabezado .= "Saldo"	                	. $p_sep_campo ;
 
	return $txt_encabezado;		
}

sub armoEncabezadoReporteMovimientoCompletoExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado 	= 	 shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	if ( $tipo_listado  eq 'RES') {
		$txt_encabezado .= "Content-Disposition: attachment;filename=movimientosresumen.xls\n\n";
	}else{
		$txt_encabezado .= "Content-Disposition: attachment;filename=movimientoscompleto.xls\n\n";
	}	
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "MOVIMIENTOS"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	if ( $tipo_listado  eq 'FULL') {
		$txt_encabezado .= "Comprobantes"		      	. $p_sep_campo ;
		$txt_encabezado .= "Fecha"				      	. $p_sep_campo ;
	}	
	$txt_encabezado .= "Dolares"           		    . $p_sep_campo ;
	
	if ( $tipo_listado  eq 'FULL') {
		$txt_encabezado .= "Pesos"           		    . $p_sep_campo ;
	}else{
		$txt_encabezado .= "Estado"           		    . $p_sep_campo ;
		$txt_encabezado .= "Fecha DA"          		    . $p_sep_campo ;
		$txt_encabezado .= "Courier"           		    . $p_sep_campo ;
	}
	return $txt_encabezado;		
}

sub armoEncabezadoReporteClienteMovimientoResumenExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;

	
	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=movimientosclienteresumen.xls\n\n";
		
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "RESUMEN DE MOVIMIENTOS POR CLIENTE "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
	$txt_encabezado .= "Sucursal"                	. $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Dolares"           		    . $p_sep_campo ;
	
	return $txt_encabezado;		
} # Fin armoEncabezadoReporteClienteMovimientoResumenExcel


sub armoEncabezadoReporteLiquidadoExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=liquidadas.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "LIQUIDACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	$txt_encabezado .= "Adelanto de Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Liquidado"           	    . $p_sep_campo ;
	
	
	return $txt_encabezado;		
}

sub ObtengoInfoCabOperacion(){
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_cod_cliente . " as codigo_cliente_tango, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_cab.fecha_da_sent', 'fmt_fecha_da_sent') . " , ";
	$queryst.=" isa_buques.id_buque 			as codigo_buque, ";
	$queryst.=" isa_buques.nombre 				as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal	as nombre_sucursal, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	#$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1=1 ";
	##isa_operaciones_cab.id_cliente		= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal	= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.="  AND EXISTS (SELECT 1 FROM isa_totales_operaciones WHERE isa_operaciones_cab.id_operacion = isa_totales_operaciones.id_operacion ) ";
	
	


	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}
		
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne ""  and $forminput->getfield('cliente') ne "0") {
		if ($forminput->getfield('tipolistado') eq 'DET' or  
			$forminput->getfield('tipolistado') eq 'LIQ' or  
			$forminput->getfield('tipolistado') eq 'CLIEVO' or 
			$forminput->getfield('tipolistado') eq 'VIA')
			{$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');}
	}
	if ($forminput->getfield('id_estado') ne "" ) 
		{$queryst.="  AND isa_operaciones_evolucion.id_estado = '" . $forminput->getfield('id_estado') . "' " ;}
	
	##$queryst.="  ORDER BY isa_operaciones_cab.id_operacion  DESC ";
	if ( $forminput->getfield('tipolistado') eq 'CLIEVO'){
		$queryst.=" ORDER BY  isa_operaciones_cab.id_cliente, substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
	}else{
		$queryst.=" ORDER BY substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
	}	
    ##$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('ObtengoInfoCabOperacion --> ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}

sub ObtengoInfoCabOperacionFIN1(){
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_cab.fecha_da_sent', 'fmt_fecha_da_sent') . " , ";
	$queryst.=" isa_buques.id_buque 			as codigo_buque, ";
	$queryst.=" isa_buques.nombre 				as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal	as nombre_sucursal, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1=1 ";
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal	= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	
	
	


	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}
		
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	$queryst.=" ORDER BY substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
	
    ##$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query para FIN1: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}

sub ObtengoInfoCabOperacionVIA(){
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
	 my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	 $Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	 my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	 $Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_cod_cliente . " as codigo_cliente_tango, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_cab.fecha_da_sent', 'fmt_fecha_da_sent') . " , ";
	$queryst.=" isa_buques.id_buque 			as codigo_buque, ";
	$queryst.=" isa_buques.nombre 				as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal 	as nombre_sucursal, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	#$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_sucursales, ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1=1 ";
	##$queryst.="  AND isa_operaciones_cab.id_cliente		= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal	= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	
	
	


	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0" ) {
		$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');
	}
	if ($forminput->getfield('id_estado') ne "" ) 
		{$queryst.="  AND isa_operaciones_evolucion.id_estado = '" . $forminput->getfield('id_estado') . "' " ;}

		# agregué el convert en la fecha porque me limitaban las horas, minutos y segundos. - MMQ
	if ($forminput->getfield('fecha_desde') ne "" ) {
		{$queryst.=" AND convert(date,isa_operaciones_evolucion.fecha, 105) >= '" . $fecha_desde->getFecha('DB') . "' ";}
	}
	if ($forminput->getfield('fecha_hasta') ne "" ) {
		{$queryst.="  AND convert(date,isa_operaciones_evolucion.fecha, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	}
	$queryst.=" ORDER BY substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
		
    ##$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('ObtengoInfoCabOperacionVIA: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}

sub ObtengoInfoCabOperacionBQL(){
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_cod_cliente . " as codigo_cliente_tango, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal		as nombre_sucursal, ";
	$queryst.=" datediff(	day, ";
	$queryst.=" 		(select max(fecha_salida_real) from isa_operaciones_puertos op ";
	$queryst.=" 		 where op.id_operacion = isa_operaciones_cab.id_operacion), ";
	$queryst.=" 		getdate() ";
	$queryst.=" ) as cant_dias, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	#$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1 = 1 ";
	##isa_operaciones_cab.id_cliente		= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.tipo			= 'NORMAL' ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal	= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.="  AND  isa_operaciones_evolucion.id_estado = 'OC' ";
	
	# Filtros
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}
	
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0" ) {
		{$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');}
	}
		
    $queryst.=" ORDER BY cant_dias DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('ObtengoInfoCabOperacion Buques a Liquidar: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     
     
###########################################################################
#
# Function: ObtengoInfoCabOperacionBLIQ
# Descripcion: Obtengo todas las operaciones submitidas, trayendo entre otras cosas la cantidad de 
#				días que pasaron entre la salida del buque y su fecha de submitted. 
# Entradas: Los datos del formulario que filtran esta consulta
# Salidas: Array con las operaciones que aplican a los filtros.
###########################################################################	 
sub ObtengoInfoCabOperacionBLIQ(){
     my $forminput   	= shift;
	 
	     
	 my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	 $Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	 my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	 $Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
     my $fechaaux = Std::Fecha->new();
     
	 
    my $queryst = "";
    
    $queryst.="SELECT ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	#$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_cod_cliente . " as codigo_cliente_tango, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.=" isa_buques.id_buque 				as codigo_buque, ";
	$queryst.=" isa_buques.nombre 					as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal	 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal 		as nombre_sucursal, ";
	$queryst.=" datediff(	day, ";
	$queryst.=" 		(select max(fecha_salida_real) from isa_operaciones_puertos op ";
	$queryst.=" 		 where op.id_operacion = isa_operaciones_cab.id_operacion), ";
	$queryst.=" 		isa_operaciones_evolucion.fecha ";
	$queryst.=" ) as cant_dias, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	#$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1 = 1 ";
	#$queryst.="  AND isa_operaciones_cab.id_cliente		= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_sucursal		= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.="  AND  isa_operaciones_evolucion.id_estado = 'SB' ";
	
	# Filtros
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}
		
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0" ) {
		{$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');}
	}
	# agregué el convert en la fecha porque me limitaban las horas, minutos y segundos. - MMQ
	if ($forminput->getfield('fecha_desde') ne "" ) {
		{$queryst.=" AND convert(date,isa_operaciones_evolucion.fecha, 105) >= '" . $fecha_desde->getFecha('DB') . "' ";}
	}
	if ($forminput->getfield('fecha_hasta') ne "" ) {
		{$queryst.="  AND convert(date,isa_operaciones_evolucion.fecha, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	}
		
    $queryst.=" ORDER BY isa_operaciones_evolucion.fecha DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query BLIQ: ' . $queryst . '  <br>');  

	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     

###########################################
# Listado Artículos x Operación
###########################################
sub listoArticulosxOpe(){

    my $arregloartxope  = shift;
    my $cantartxope     = shift;
	my $operacionaux	= shift;
	my $salida			= shift;
	
	my $id_operacion = $arregloartxope->[0]{'id_operacion'};
	    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		#==== Header de la Columna Operación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación: ');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la desc. operación
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','operacion_desc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content', $operacionaux->getProperty('nro_ext_operacion') );
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$listado_html .= "</tr>\n";

		$listado_html .= "<tr>\n";	
		
		#==== Header de la Columna Artículo 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_articulo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Artículo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Proformado/Aju
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_proformado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proformado/Ajustado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Agregado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_preliquidado_aju');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Preliq. Ajuste');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Total costos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_costos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total Costos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Facturado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_facturado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Facturado Provee');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	}	
	
	my $ind_art		= -1;
	my $articuant 	= -1;
	my $proformado	= 0.0;
	my $ajustado 	= 0.0;
	my $descart = "";
	my $tot_prof_operacion = 0.0;
	my $tot_ajus_operacion = 0.0;
	my $tot_gral_operacion = 0.0;
	my $tot_facturado 	   = 0.0;
	my $flag = 0;
	my $arreglo_listado;
	
	for (my $x_articulo=0; $x_articulo<=$cantartxope; $x_articulo++)
	{
	    $Std::Config::debugging_digikol->ShowOnDebug('x_articulo = ' . $x_articulo . '    -- > COD_ARTICU : ' . $arregloartxope->[$x_articulo]{'COD_ARTICU'} . '  <br>');   
		if ($arregloartxope->[$x_articulo]{'COD_ARTICU'} ne $articuant)
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Codigo distinto... <br>');   
			if ( $flag eq 1)
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Dentro del if flag... <br>');   
				my $queryst =" SELECT  COD_ARTICU, sum(total_factura) as total_arti" ;
				$queryst.=    " FROM TotalFACsxArtxOpe(" . $id_operacion . ") ";
				$queryst.=    " WHERE COD_ARTICU = '" . $articuant . "' ";
				$queryst.=    " GROUP BY COD_ARTICU "; 
	
				$Std::Config::debugging_digikol->ShowOnDebug('Query Monto de facturas x Articulos : ' . $queryst . '  <br>');                             
				my $query		= Std::Query->new($conexionbd->conexion());
				my $total_facturas_art = $query->queryrecord($queryst);
							
				if ( $salida eq 'EX')
				{
					$arreglo_listado->[$ind_art]{'COD_ARTICU'} 		= $articuant;
					$arreglo_listado->[$ind_art]{'desc_item'} 		= $descart;
					$arreglo_listado->[$ind_art]{'id_operacion'}	= $id_operacion;
					$arreglo_listado->[$ind_art]{'proformado'}		= $proformado;
					$arreglo_listado->[$ind_art]{'ajustes'}			= $ajustado;
					$arreglo_listado->[$ind_art]{'total_arti'}		= $total_facturas_art->{'total_arti'};
				} else 
				{
					$listado_html .= "<tr>\n";
				
					#==== Detalle de la Columna ARTICULO
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','art_' . $ind_art );
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $descart . "(" 
											. $articuant . ") " );
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Detalle de la Columna Proformado
					my $numero = Std::Numero->new($proformado);
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','proformado_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Ajustes
					my $numero = Std::Numero->new($ajustado);
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','Ajus_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					if ($ajustado) 
					{
						$tag->setproperty('content',$content);
					}else { 
					$tag->setproperty('content','');
					} 				
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Total x operacion
					my $numero = Std::Numero->new($proformado + $ajustado);
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
							
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Detalle de la Columna Facturado
					my $numero = Std::Numero->new($total_facturas_art->{'total_arti'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','facturado_total_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					$tot_prof_operacion = $tot_prof_operacion + $proformado;
					$tot_ajus_operacion = $tot_ajus_operacion + $ajustado;
					$tot_gral_operacion = $tot_gral_operacion + $proformado + $ajustado;
					$tot_facturado		= $tot_facturado + $total_facturas_art->{'total_arti'};
					
				
					$listado_html .= "</tr>\n";		
				} ## fin else
			} ## fin if flag
			 
			$flag = 1;
			$articuant    = $arregloartxope->[$x_articulo]{'COD_ARTICU'};
			$descart	  = $arregloartxope->[$x_articulo]{'desc_item'};
			$Std::Config::debugging_digikol->ShowOnDebug('seteo articuant...' . $articuant . '  <br>');  
			$ind_art ++;
    					
			$proformado	= 0.0;
			$ajustado 	= 0.0;
			
			
		}
		
		if ( $arregloartxope->[$x_articulo]{'tipo_item'} eq 'Proformado' )
		{
			$proformado = $proformado + $arregloartxope->[$x_articulo]{'precio_total_real'};
		}else{
			$ajustado = $ajustado + $arregloartxope->[$x_articulo]{'precio_total_real'};
		}
	} # Fin del for de articulos	
	

	if ($cantartxope == 0)
	    {$listado_html = "No hay Artículos.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoArticulosxOpe($arreglo_listado, 
															$ind_art, 
															$operacionaux->getProperty('nro_ext_operacion'));
		}else{	
        
			$listado_html .= "<tr>\n";
			
			#==== Pie de la Columna Artículos
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_articulo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Proformado
			my $content="";
            my $numero = Std::Numero->new($tot_prof_operacion);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_proformado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Ajustado
			my $numero = Std::Numero->new($tot_ajus_operacion);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_ajustes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Total
			my $numero = Std::Numero->new($tot_gral_operacion);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_tot_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Facturado
			my $numero = Std::Numero->new($tot_facturado);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_Facturado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

###########################################
# Listado Artículos Gral x Operación
###########################################
sub listoArticulosGralxOpe(){

    my $arregloartxope  = shift;
    my $cantartxope     = shift;
	my $operacionaux	= shift;
	my $salida			= shift;
	
	my $id_operacion = $arregloartxope->[0]{'id_operacion'};
	    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		#==== Header de la Columna Operación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación: ');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la desc. operación
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','operacion_desc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content', $operacionaux->getProperty('nro_ext_operacion') );
		my $atributos=undef;
		$atributos->{'colspan'}='8';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$listado_html .= "</tr>\n";

		$listado_html .= "<tr>\n";	
		
		#==== Header de la Columna Artículo 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_articulo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Artículo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Agregado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_preliquidado_aju');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Ajustado en Preliq');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Facturado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_facturado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Facturas de Provee');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Total costos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_costos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total Costos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Header de la Columna Imp en preliquidacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_en_preliq');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Preliquidado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Imp en preliquidacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_imp_aplic_preliq');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Aplic. costo en preliq');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna En pedido
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_ped_vta');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Pedido de Vta');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna En Vtas
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_vtas');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','En Vtas');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		


		
	}	
	
	my $ind_art		= -1;
	my $articuant 	= -1;
	my $id_itemant	= -1;
	my $proformado	= 0.0;
	my $ajustado 	= 0.0;
	my $descart = "";
	my $tot_prof_operacion  = 0.0;
	my $tot_ajus_operacion  = 0.0;
	my $tot_gral_operacion  = 0.0;
	my $tot_facturado 	    = 0.0;
	my $tot_vtas	    	= 0.0;
	my $tot_imp_en_preliq 	= 0.0;
	my $tot_bonif_en_preliq = 0.0;
	my $tot_imp_apli_preliq = 0.0; 
	my $tot_imp_pedidos		= 0.0;
	my $flag = 0;
	my $arreglo_listado;
	
	for (my $x_articulo=0; $x_articulo<=$cantartxope; $x_articulo++)
	{
	    $Std::Config::debugging_digikol->ShowOnDebug('x_articulo = ' . $x_articulo . '    -- > COD_ARTICU : ' . $arregloartxope->[$x_articulo]{'COD_ARTICU'} . '  <br>');   
		if ($arregloartxope->[$x_articulo]{'COD_ARTICU'} ne $articuant)
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Codigo distinto... <br>');   
			if ( $flag eq 1)
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Dentro del if flag...Calculo lo facturado <br>');   
				my $queryst =" SELECT  COD_ARTICU, sum(total_factura) as total_arti" ;
				$queryst.=    " FROM TotalFACsxArtxOpe(" . $id_operacion . ") ";
				$queryst.=    " WHERE COD_ARTICU = '" . $articuant . "' ";
				$queryst.=    " GROUP BY COD_ARTICU "; 
	
				$Std::Config::debugging_digikol->ShowOnDebug('Query Monto de facturas x Articulos : ' . $queryst . '  <br>');                             
				my $query		= Std::Query->new($conexionbd->conexion());
				my $total_facturas_art = $query->queryrecord($queryst);
				
				$Std::Config::debugging_digikol->ShowOnDebug('Calculo lo preliquidado <br>');   
				my $queryst =" SELECT  id_item, sum(importe_liq) as importe_liq, sum(bonif_liq) as bonif_liq, 
										sum(importe_aplicado) as importe_aplicado" ;
				$queryst.=    " FROM PreliqxItemxOpeART(" . $id_operacion . " , '" . $articuant . "') ";
				$queryst.=    " GROUP BY id_item "; 
	
				$Std::Config::debugging_digikol->ShowOnDebug('Query Monto preliquidado : ' . $queryst . '  <br>');                             
				my $query		= Std::Query->new($conexionbd->conexion());
				my $total_preliquidado_art = $query->queryrecord($queryst);
				
				$Std::Config::debugging_digikol->ShowOnDebug('Calculo imp en PEDIDOS <br>');   
				my $queryst =" SELECT  item, sum(monto_liq) as monto_liq " ;
				$queryst.=    " FROM ImpPEDxItemxOpeART(" . $id_operacion . " ,'" . $articuant . "') ";
				$queryst.=    " GROUP BY item "; 
	
				$Std::Config::debugging_digikol->ShowOnDebug('Query Monto en pedidos : ' . $queryst . '  <br>');                             
				my $query		= Std::Query->new($conexionbd->conexion());
				my $total_en_ped_art = $query->queryrecord($queryst);
				
				$queryst =" SELECT  cod_articu, sum(importe_articu) as importe_articu ";
				$queryst.="  FROM  VtasxART('" . 
									$operacionaux->getProperty('nro_ext_operacion') . "', '" . 
									$articuant . "') ";
				$queryst.=    " GROUP BY cod_articu "; 					
				$Std::Config::debugging_digikol->ShowOnDebug('Query Vtas x Articulo : ' . $queryst . '  <br>');                             
				my $query		= Std::Query->new($conexionbd->conexion());
				my $total_vtas_art = $query->queryrecord($queryst);
		
									
				if ( $salida eq 'EX')
				{
					$arreglo_listado->[$ind_art]{'COD_ARTICU'} 			= $articuant;
					$arreglo_listado->[$ind_art]{'desc_item'} 			= $descart;
					$arreglo_listado->[$ind_art]{'id_operacion'}		= $id_operacion;
					$arreglo_listado->[$ind_art]{'ajustes'}				= $ajustado;
					$arreglo_listado->[$ind_art]{'total_arti'}			= $total_facturas_art->{'total_arti'};
					$arreglo_listado->[$ind_art]{'total_preliquidado'}	= $total_preliquidado_art->{'importe_liq'};
					$arreglo_listado->[$ind_art]{'total_import_aplic_preliq'}	= $total_preliquidado_art->{'importe_aplicado'};
					$arreglo_listado->[$ind_art]{'total_imp_en_pedidos'}	= $total_en_ped_art->{'monto_liq'};
					$arreglo_listado->[$ind_art]{'total_vtas_art'}		= $total_vtas_art->{'importe_articu'};
					
				} else 
				{
					$listado_html .= "<tr>\n";
				
					#==== Detalle de la Columna ARTICULO
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','art_' . $ind_art );
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $descart . "(" 
											. $articuant . ") " );
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Detalle de la Columna Ajustes
					my $numero = Std::Numero->new($ajustado);
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','Ajus_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					if ($ajustado) 
					{
						$tag->setproperty('content',$content);
					}else { 
					$tag->setproperty('content','');
					} 				
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Facturado
					my $numero = Std::Numero->new($total_facturas_art->{'total_arti'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','facturado_total_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Total x operacion
					my $numero = Std::Numero->new( $ajustado + $total_facturas_art->{'total_arti'} );
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
							
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
				
					#==== Detalle de la Columna Importe en preliquidacion
					my $numero = Std::Numero->new($total_preliquidado_art->{'importe_liq'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_imp_en_preliq_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Importe aplicado en preliquidacion
					my $numero = Std::Numero->new($total_preliquidado_art->{'importe_aplicado'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_importe_aplicado_preliq_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Importe aplicado en pedidos
					my $numero = Std::Numero->new($total_en_ped_art->{'monto_liq'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_importe_en_pedido_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Importe Vtas
					my $numero = Std::Numero->new($total_vtas_art->{'importe_articu'});
					my $content	= $numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','total_vtas_x_art_' . $ind_art);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					$tot_ajus_operacion 	= $tot_ajus_operacion + $ajustado;
					$tot_imp_en_preliq 		= $tot_imp_en_preliq + $total_preliquidado_art->{'importe_liq'};
					$tot_bonif_en_preliq 	= $tot_bonif_en_preliq + $total_preliquidado_art->{'bonif_liq'};
					$tot_imp_apli_preliq 	= $tot_imp_apli_preliq + $total_preliquidado_art->{'importe_aplicado'};
					$tot_imp_pedidos		= $tot_imp_pedidos + $total_en_ped_art->{'monto_liq'};
					$tot_gral_operacion 	= $tot_gral_operacion +  $total_facturas_art->{'total_arti'} + $ajustado;
					$tot_facturado			= $tot_facturado + $total_facturas_art->{'total_arti'};
					$tot_vtas				= $tot_vtas + $total_vtas_art->{'importe_articu'};
					
				
					$listado_html .= "</tr>\n";		
				} ## fin else
			} ## fin if flag
			 
			$flag = 1;
			$articuant    = $arregloartxope->[$x_articulo]{'COD_ARTICU'};
			$descart	  = $arregloartxope->[$x_articulo]{'desc_item'};
			$id_itemant    = $arregloartxope->[$x_articulo]{'id_item'};
			$Std::Config::debugging_digikol->ShowOnDebug('seteo articuant...' . $articuant . '  <br>');  
			$ind_art ++;
    					
			$proformado			= 0.0;
			$ajustado 			= 0.0;
		
		}
		
		if ( $arregloartxope->[$x_articulo]{'tipo_item'} eq 'Proformado' )
		{
			$proformado = $proformado + $arregloartxope->[$x_articulo]{'precio_total_real'};
		}else{
			$ajustado = $ajustado + $arregloartxope->[$x_articulo]{'precio_total_real'};
		}
	} # Fin del for de articulos	
	

	if ($cantartxope == 0)
	    {$listado_html = "No hay Artículos.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoArticulosxGralOpe($arreglo_listado, 
															$ind_art, 
															$operacionaux->getProperty('nro_ext_operacion'));
		}else{	
        
			$listado_html .= "<tr>\n";
			
			#==== Pie de la Columna Artículos
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_articulo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Ajustado
			my $numero = Std::Numero->new($tot_ajus_operacion);
            my $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_ajustes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Facturado
			my $numero = Std::Numero->new($tot_facturado);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_Facturado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Total
			my $numero = Std::Numero->new($tot_gral_operacion);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_tot_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna imp en preliq
			my $numero = Std::Numero->new($tot_imp_en_preliq);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_imp_en_preliq');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
					
			#==== Detalle de la Columna imp apli preliq.
			my $numero = Std::Numero->new($tot_imp_apli_preliq);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_apli_preliq');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			#==== Detalle de la Columna imp en pedidos
			my $numero = Std::Numero->new($tot_imp_pedidos);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_imp_pedidos');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna imp en pedidos
			my $numero = Std::Numero->new($tot_vtas);
            $content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_vtas');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}
sub imprimoListadoArticulosxOpe{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $nro_ext_operacion = shift;
	
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	
	$file_name = "Articulos_x_ope_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Articulos_x_ope.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 80);
	    $worksheet->set_column(1, 1, 30);
		$worksheet->set_column(2, 2, 20);
		$worksheet->set_column(3, 3, 20);
	    $worksheet->set_column(4, 4, 30);
	 

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'OPERACION', 			$header);
		
		$worksheet->write($head_line, 1, $nro_ext_operacion, 	$header);
		$head_line = $head_line + 2;
		
	    $worksheet->write($head_line, 0, 'ITEM', 				$header);
		$worksheet->write($head_line, 1, 'PROFORMADO/AJUSTADO',	$header);
		$worksheet->write($head_line, 2, 'PRELIQ. AJUSTE' , 	$header);
	    $worksheet->write($head_line, 3, 'TOTAL x ITEM', 		$header);
		$worksheet->write($head_line, 4, 'FACTURADO PROVEE', 	$header);
			

	my $rec_line = $head_line + 1;	
	my $tot_proformado 	= 0;
	my $tot_ajuste 		= 0;
	my $tot_operacion 	= 0;
	my $tot_facturado 	= 0; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		$tot_ajuste 	= $tot_ajuste + $arreglo_listado->[$x_operaciones]{'ajustes'};
		$tot_proformado = $tot_proformado + $arreglo_listado->[$x_operaciones]{'proformado'};
		$tot_operacion 	= $tot_operacion + 
								( $arreglo_listado->[$x_operaciones]{'ajustes'} + $arreglo_listado->[$x_operaciones]{'proformado'});
		$tot_facturado 	= $tot_facturado + 	$arreglo_listado->[$x_operaciones]{'total_arti'};					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'desc_item'} . 
										"(" . $arreglo_listado->[$x_operaciones]{'COD_ARTICU'} . ")", 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'proformado'} , 		$f_price);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'ajustes'}, 	  		$f_price);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'proformado'} 
											+ $arreglo_listado->[$x_operaciones]{'ajustes'}, 	$f_price);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'total_arti'},    	$f_price);
				
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
	$worksheet->write($rec_line, 0, "TOTALES"		, 	$header);
	$worksheet->write($rec_line, 1, $tot_proformado , 	$f_price_head);
	$worksheet->write($rec_line, 2, $tot_ajuste, 	  	$f_price_head);
	$worksheet->write($rec_line, 3, $tot_operacion, 	$f_price_head);
	$worksheet->write($rec_line, 4, $tot_facturado,    	$f_price_head);
	$rec_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoArticulosxOpe

 sub imprimoListadoArticulosxGralOpe{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $nro_ext_operacion = shift;
	
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	
	$file_name = "Articulos_x_ope_ctl_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Articulos_x_ope_gral.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 80);
	    $worksheet->set_column(1, 1, 25);
		$worksheet->set_column(2, 2, 25);
		$worksheet->set_column(3, 3, 25);
	    $worksheet->set_column(4, 4, 25);
		$worksheet->set_column(5, 5, 25);
		$worksheet->set_column(6, 6, 25);
		$worksheet->set_column(7, 7, 25);
	 

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'OPERACION', 			$header);
		
		$worksheet->write($head_line, 1, $nro_ext_operacion, 	$header);
		$head_line = $head_line + 2;
		
	    $worksheet->write($head_line, 0, 'ITEM', 					$header);
		$worksheet->write($head_line, 1, 'PRELIQ. AJUSTE' , 		$header);
	    $worksheet->write($head_line, 2, 'FACT. PROVEE', 		$header);
		$worksheet->write($head_line, 3, 'TOT. COSTOS', 			$header);
		$worksheet->write($head_line, 4, 'PRELIQUIDADO', 			$header);
		$worksheet->write($head_line, 5, 'FACT APLIC PRELIQ', 		$header);
		$worksheet->write($head_line, 6, 'EN PEDIDO DE VTA', 		$header);
		$worksheet->write($head_line, 7, 'FACTURADO VTA', 		$header);
			

	my $rec_line = $head_line + 1;	
	my $tot_proformado 	= 0;
	my $tot_ajuste 		= 0;
	my $tot_operacion 	= 0;
	my $tot_facturado 	= 0; 
	my $tot_preliquidado	= 0;
	my $tot_imp_apli_preliq	= 0;
	my $tot_imp_pedidos = 0;
	my $tot_vtas	= 0;
	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		$tot_ajuste 			= $tot_ajuste + $arreglo_listado->[$x_operaciones]{'ajustes'};
		$tot_operacion 			= $tot_operacion + 
								( $arreglo_listado->[$x_operaciones]{'ajustes'} + $arreglo_listado->[$x_operaciones]{'total_arti'});
		$tot_facturado 			= $tot_facturado + 	$arreglo_listado->[$x_operaciones]{'total_arti'};
		$tot_preliquidado 		= $tot_preliquidado + $arreglo_listado->[$x_operaciones]{'total_preliquidado'};
		$tot_imp_apli_preliq 	= $tot_imp_apli_preliq + $arreglo_listado->[$x_operaciones]{'total_import_aplic_preliq'};
		$tot_imp_pedidos 		= $tot_imp_pedidos + $arreglo_listado->[$x_operaciones]{'total_imp_en_pedidos'};
		$tot_vtas 				= $tot_vtas + $arreglo_listado->[$x_operaciones]{'total_vtas_art'};
		
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'desc_item'} . 
							"(" . $arreglo_listado->[$x_operaciones]{'COD_ARTICU'} . ")", 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'ajustes'}, 	  		$f_price);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'total_arti'},    	$f_price);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'total_arti'} 
											+ $arreglo_listado->[$x_operaciones]{'ajustes'}, 	$f_price);
		
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'total_preliquidado'} 
											, 	$f_price);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'total_import_aplic_preliq'} 
											, 	$f_price);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'total_imp_en_pedidos'} 
											, 	$f_price);	
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'total_vtas_art'} 
											, 	$f_price);											
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
	$worksheet->write($rec_line, 0, "TOTALES"		, 		$header);
	$worksheet->write($rec_line, 1, $tot_ajuste 	, 		$f_price_head);
	$worksheet->write($rec_line, 2, $tot_facturado	, 	  	$f_price_head);
	$worksheet->write($rec_line, 3, $tot_operacion	, 		$f_price_head);
	$worksheet->write($rec_line, 4, $tot_preliquidado,    	$f_price_head);
	$worksheet->write($rec_line, 5, $tot_imp_apli_preliq,   $f_price_head);
	$worksheet->write($rec_line, 6, $tot_imp_pedidos,    	$f_price_head);
	$worksheet->write($rec_line, 7, $tot_vtas		,    	$f_price_head);
	$rec_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoArticulosxOpe
     	 
###########################################
# Listado de Operaciones con detalle de puertos
###########################################
sub listoOperacionesPuertos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado Actual
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_ope');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado.Operac');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	    #==== Header de la Columna Fecha Desde
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_desde');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.desde');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Hasta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_hasta');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.hasta');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	
	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_ajustado        = 0;
	my $tot_fact_provee     = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_saldo           = 0;
	my $tot_fact_cliente	= 0;
	my $arreglo_listado;
	
	my $ind_ope	= 0;
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
		##$fecha_partida      = $operacionaux->getFechaPartida();
		my $clienteaux = Ope::Cliente->new($conexionbd->conexion(), 
												$arreglooperaciones->[$x_operaciones]{'id_sucursal'},
												$arreglooperaciones->[$x_operaciones]{'id_cliente'});
		## Traigo los puertos
		(my $arreglopuertos, my $cantpuertos, my $errores) = $operacionaux->GetDatosPuertosOperacion('','FECHA');
		my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
		if (!$content)	{$content	= "Sin asignar";}
		# Recorro los puertos
		for ( my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
		{
			if ( $salida eq 'EX')
			{
				$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};;
				$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $operacionaux->getProperty('id_operacion');
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $content;
				$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
				$arreglo_listado->[$ind_ope]{'nombre_cliente'} 			= $clienteaux->getProperty('descripcion');
				$arreglo_listado->[$ind_ope]{'estado_operac'} 			= $operacionaux->getProperty('desc_estado_actual');
				$arreglo_listado->[$ind_ope]{'puerto'}	 				= $arreglopuertos->[$x_puertos]{'puerto'};
				$arreglo_listado->[$ind_ope]{'fecha_desde'} 			= $arreglopuertos->[$x_puertos]{'entrada_real'};
				$arreglo_listado->[$ind_ope]{'fecha_hasta'} 			= $arreglopuertos->[$x_puertos]{'salida_real'};
				##$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $fecha_partida;
				$ind_ope++;
			}else{		
				$listado_html .= "<tr>\n";
				
				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','suc_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro de Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				if ($x_puertos eq 0) {
					$tag->setproperty('content',$content);
				} else { 
					$tag->setproperty('content','');
				} 
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
				if ($x_puertos eq 0) {
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
				} else { 
					$tag->setproperty('content','');
				} 				
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
				if ($x_puertos eq 0) {
					$tag->setproperty('content',$clienteaux->getProperty('descripcion'));
				} else { 
					$tag->setproperty('content','');
				} 				
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_ope_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
				if ($x_puertos eq 0) {
					$tag->setproperty('content', $operacionaux->getProperty('desc_estado_actual'));
				} else { 
					$tag->setproperty('content','');
				}
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Puerto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','puerto_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'puerto'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha Desde
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_desde_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'entrada_real'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_hasta_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'salida_real'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$operacionaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
				$listado_html .= "</tr>\n";		
			}        
		} # Fin de puertos	
	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoPuertosExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";
			
			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna estado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_estado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna fecha Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fdesde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna fecha hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fhasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
	        #==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

###########################################
# Listado Completo de las Operaciones - Listado RESUMEN
###########################################
sub listoOperaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_id_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Ajustada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_ajustada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Ajustada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna fecha
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_ajustada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.Ajust');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Operador
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operador');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operador');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna Fecha de Partida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_partida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','ETS............');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Total Proformado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_proformado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proformado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	    #==== Header de la Columna Total Ajustado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_ajustado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Ajustado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Cobrado de Clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_recibos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fondos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Saldo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_saldo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Saldo (Ajust - Adel)');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Porcentaje recibido
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_porrec');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','%.Recibido');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado Actual
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_ope');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado.Operac');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Header de la Columna Pagado a proveedores
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_pagado_proveedores');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fact_Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Header de la Columna Facturado a  Clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_facturado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fact_ISA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Observaciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Observaciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Observaciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	
	
	my $fecha_partida       = "";
	my $observaciones = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_ajustado        = 0;
	my $tot_fact_provee     = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_saldo           = 0;
	my $tot_fact_cliente	= 0;
	my $arreglo_listado;
	
	my $muestro_ope	= 1;
	my $ind_ope	= 0;
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
									$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		$fecha_partida      = $operacionaux->getFechaPartida();
		$observaciones 		= substr($operacionaux->getProperty('observaciones'), 0,70);
			
		if ( $filtro_fecha ne ""){
			my $fpartida = Std::Fecha->new($fecha_partida);
		 	my $f_part  = ymd($fpartida->getAnio, $fpartida->getMes,$fpartida->getDia);
			my $f_today = today();
			
			if ( $filtro_fecha eq 'ANTES'){
				if ( $f_part >= $f_today ){
					# Despues o igual a hoy
					$Std::Config::debugging_digikol->ShowOnDebug('Hoy  menor o igual a fpartida	: ' . today() . '<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Hoy  menor o igual a fpartida 	: ' . $f_part . '<br>');
					$muestro_ope = 0;
				}
			}else {
					if ( $f_part < $f_today ){
						# antes
						$Std::Config::debugging_digikol->ShowOnDebug('Hoy  menor o igual a fpartida	: ' . today() . '<br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Hoy  menor o igual a fpartida 	: ' . $f_part . '<br>');
						$muestro_ope = 0;
					}
			}		
		}else{ $Std::Config::debugging_digikol->ShowOnDebug('Combo fecha vacio	<br>');}
	     
		if ( $muestro_ope eq 1)
		{ # Puedo mostrar la operacion 
			my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion());
			# No voy a tomar más los commprobantes a clientes de lo aplicado a las preliquidaciones0
			#, los voy a tomar directamente de tango  a pedido del cliente
			$Std::Config::debugging_digikol->ShowOnDebug('  <br> ... Consulto facturación ISA: <br>');
			 my $query			= Std::Query->new($conexionbd->conexion());
			# my $totalFacturadoClientes = $preliqaux->getImporteComprobantesAplicadosenTango(
									# $operacionaux->getProperty('nro_ext_operacion'), 
									# $arreglooperaciones->[$x_operaciones]{'id_sucursal'});	
			my $queryst = "";
	        $queryst.=" SELECT  dbo.FGetImporteComprobantesEmitidosxOpe('" . 
												$operacionaux->getProperty('nro_ext_operacion') . 
												"') as total_facturado";
			my $facturadoaux			= $query->queryrecord($queryst);
			my $totalFacturadoClientes 	= $facturadoaux->{'total_facturado'};
			$Std::Config::debugging_digikol->ShowOnDebug('totalFacturadoClientes: ' . $totalFacturadoClientes . '<br>');									
		    
	        $queryst =" SELECT  * ";
		    $queryst.=" FROM isa_totales_operaciones";
		    $queryst.=" WHERE 1=1 ";
		    $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
		   
			my $totales_opeaux	= $query->queryrecord($queryst);
			my $saldo 			= $totales_opeaux->{'tot_ajustado'} - $totales_opeaux->{'tot_adel_cli'} ;
			## Facturado por el proveedor + las (PROC-PRC)
			my $factprovee		= $totales_opeaux->{'tot_proveedores'} + $totales_opeaux->{'tot_adel_prov'};
			my $rec_porc 		= 0;
			$Std::Config::debugging_digikol->ShowOnDebug('ajustado: ' . $totales_opeaux->{'tot_ajustado'} . '<br>');
			if ( $totales_opeaux->{'tot_ajustado'} > 0.00 ){
				$rec_porc = $totales_opeaux->{'tot_adel_cli'}/$totales_opeaux->{'tot_ajustado'};
			}
			$Std::Config::debugging_digikol->ShowOnDebug('rec: ' . $rec_porc . '<br>');
			my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), 
						$arreglooperaciones->[$x_operaciones]{'id_sucursal'});
			my $cliente_aux  = Ope::Cliente->new($conexionbd->conexion(),
											$arreglooperaciones->[$x_operaciones]{'id_sucursal'},
											$arreglooperaciones->[$x_operaciones]{'id_cliente'} );
											
			if (!$content)	{$content	= "Sin asignar";}
			if ( $salida eq 'EX')
				{
						$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $sucursal_aux->getProperty('nombre_sucursal');
						$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $operacionaux->getProperty('id_operacion');
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $content;
						$arreglo_listado->[$ind_ope]{'observaciones'}			= $observaciones;
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'nombre_cliente'} 			= $cliente_aux->getProperty('descripcion');
						$arreglo_listado->[$ind_ope]{'prof_ajustado'} 			= $operacionaux->getProperty('prof_ajustado');
						$arreglo_listado->[$ind_ope]{'fecha_ajustado'} 			= $operacionaux->getProperty('fecha_ajustado');
						$arreglo_listado->[$ind_ope]{'id_usuario_ope'} 			= $operacionaux->getProperty('id_usuario_ope');
						$arreglo_listado->[$ind_ope]{'estado_operac'} 			= $operacionaux->getProperty('desc_estado_actual');
						$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $fecha_partida;
						$arreglo_listado->[$ind_ope]{'tot_proformado'}			= $totales_opeaux->{'tot_proformado'};
						$arreglo_listado->[$ind_ope]{'tot_ajustado'}			= $totales_opeaux->{'tot_ajustado'};
						$arreglo_listado->[$ind_ope]{'tot_proveedores'}			= $factprovee;
						$arreglo_listado->[$ind_ope]{'tot_adel_cli'}			= $totales_opeaux->{'tot_adel_cli'};
						if ( $totalFacturadoClientes eq "") { $totalFacturadoClientes = 0.00; }
						$arreglo_listado->[$ind_ope]{'tot_facturadoacli'}		= $totalFacturadoClientes;
					    $arreglo_listado->[$ind_ope]{'saldo'}					= $saldo;
					    $arreglo_listado->[$ind_ope]{'porrec'}					= $rec_porc * 100 ;
						$ind_ope++;
				}else{		
						$listado_html .= "<tr>\n";
						
						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','sucursal_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$sucursal_aux->getProperty('nombre_sucursal'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna Nro de Operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna cliente
						
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','cliente_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $cliente_aux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna prof_ajustado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','flagajust_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						if ($operacionaux->getProperty('prof_ajustado')) {
							$tag->setproperty('content', $operacionaux->getProperty('prof_ajustado'));
						} else { 
							$tag->setproperty('content',"&nbsp");
						}
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna fecha ajustado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fec_ajustado_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						if ($operacionaux->getProperty('fecha_ajustado')) {
							$tag->setproperty('content', $operacionaux->getProperty('fecha_ajustado'));
						} else { 
							$tag->setproperty('content',"&nbsp");
						}
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna usuario operativo
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','usu_ope__' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						if ($operacionaux->getProperty('id_usuario_ope')) {
							$tag->setproperty('content', $operacionaux->getProperty('id_usuario_ope'));
						} else { 
							$tag->setproperty('content',"&nbsp");
						}
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Fecha Partida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_partida_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $fecha_partida);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Total Proformado
				        $tot_proformado = $tot_proformado + $totales_opeaux->{'tot_proformado'};
				        $numero = Std::Numero->new($totales_opeaux->{'tot_proformado'});
				        my $content	= $numero->FormatoNumero('MONEDA');
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_cotiz_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
			        
				        #==== Detalle de la Columna Total Ajustado
				        $tot_ajustado = $tot_ajustado + $totales_opeaux->{'tot_ajustado'};
				        $numero = Std::Numero->new($totales_opeaux->{'tot_ajustado'});
				        my $content	= $numero->FormatoNumero('MONEDA');
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_real_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();

				        #==== Detalle de la Columna Total Adelantado Cliente
						$tot_adel_cli = $tot_adel_cli + $totales_opeaux->{'tot_adel_cli'};
				        $numero = Std::Numero->new($totales_opeaux->{'tot_adel_cli'});
				        my $content	= $numero->FormatoNumero('MONEDA');
						my $nro_estilo = "";
				        if ( $totales_opeaux->{'tot_adel_cli'} == 0.00 )
				            {$nro_estilo = $Std::Theme::EstiloCeldaNumeroRojo;}
		                else
		                    {$nro_estilo = $Std::Theme::EstiloCeldaNumero;}
		                my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','fondo_' . $x_operaciones);
				        $tag->setproperty('clasecss',$nro_estilo);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Saldo
				        $tot_saldo = $tot_saldo + $saldo;
				        $numero = Std::Numero->new($saldo);
				        my $content	= $numero->FormatoNumero('MONEDA');
				        my $nro_estilo = $Std::Theme::EstiloCeldaNumero;
		                my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','saldo_' . $x_operaciones);
				        $tag->setproperty('clasecss',$nro_estilo);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna % recibido
				        $numero = Std::Numero->new($rec_porc);
						my $content	= $numero->FormatoNumero('PORCENTAJE');
				        my $nro_estilo = $Std::Theme::EstiloCeldaNumero;
		                my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','porrec_' . $x_operaciones);
				        $tag->setproperty('clasecss',$nro_estilo);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Estado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','estado_ope_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $operacionaux->getProperty('desc_estado_actual'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Total Factura de proveedores
			            $tot_fact_provee = $tot_fact_provee + $factprovee; 
				        $numero = Std::Numero->new($factprovee);
				        my $content	= $numero->FormatoNumero('MONEDA');
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_facturas_provee' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        
						
						#==== Detalle de la Columna Facturado ISA ( FACs - N/Cs )
				        $tot_fact_cliente = $tot_fact_cliente + $totalFacturadoClientes; 
				        $numero = Std::Numero->new($totalFacturadoClientes);
				        my $content	= $numero->FormatoNumero('MONEDA');
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_fact_isa' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
			        
						#==== Detalle de la Columna Observaciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','observaciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$observaciones);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						
				       	#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						$listado_html .= "</tr>\n";		
				}        
			} else { $muestro_ope = 1; }        

	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoResumenExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";
			
			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna flag ajsu
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_flag');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna fecha_ajsutado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_ajustado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna usuario
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_usuario');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			

			#==== Pie de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_partida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Proformado
			my $content="";
			my $numero = Std::Numero->new($tot_proformado);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_proformado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
	        #==== Pie de la Columna Ajustado
			my $content="";
			my $numero = Std::Numero->new($tot_ajustado);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_ajustado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Adelando  de Cliente
			my $content="";
			my $numero = Std::Numero->new($tot_adel_cli);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_adel_cli');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Saldo
			my $content="";
			my $numero = Std::Numero->new($tot_saldo);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_saldo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Porcentaje recibido
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_porrec');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			

			#==== Pie de la Columna estado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_estado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        
	        #==== Pie de la Columna Facturas de Proveedores
			my $content="";
			my $numero = Std::Numero->new($tot_fact_provee);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_provee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        
	       #==== Pie de la Columna Fact. ISA
			my $content="";
			my $numero = Std::Numero->new($tot_fact_cliente);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_isa');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
				#==== Detalle de la Columna Observaciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_observaciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

sub listoOperacionesVIA(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto Entrada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna fecha Entrada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_entrada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Entrada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Puerto Salida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto_salida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto Salida');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna fecha Entrada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_salida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Salida');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	
	
	my $fecha_partida       = "";
	my $observaciones = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_ajustado        = 0;
	my $tot_fact_provee     = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_saldo           = 0;
	my $tot_fact_cliente	= 0;
	my $arreglo_listado;
	
	
	my $ind_ope	= 0;
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
					$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
        my $queryst = "";		
		
			# Puedo mostrar la operacion 
			## Busco el puerto de entrada
			my $fechaaux = Std::Fecha->new();
			$queryst = "SELECT  oc.id_operacion, op.parada, op.id_puerto, pu.descripcion nom_puerto_ent,"; 
			$queryst .=  $fechaaux->getSqlServerSelect('op.fecha_entrada_real', 'fecha_entrada') . " 
						FROM isa_operaciones_cab oc, isa_operaciones_puertos op, isa_puertos pu
						WHERE oc.id_operacion = op.id_operacion
						AND op.parada = ( SELECT min(parada) FROM isa_operaciones_puertos p 
											WHERE p.id_operacion = oc.id_operacion)
						AND pu.id_puerto = op.id_puerto	
						AND oc.id_operacion = " . $operacionaux->getProperty('id_operacion');
			my $query				= Std::Query->new($conexionbd->conexion());
			my $puerto_entrada_rec	= $query->queryrecord($queryst);
			#$Std::Config::debugging_digikol->ShowOnDebug('Consulta puerto entrada: ' . $queryst . '	<br>');
						
			## Busco el puerto de salida
			$queryst = "SELECT  oc.id_operacion, op.parada, op.id_puerto, pu.descripcion nom_puerto_sal, ";
			$queryst .=  $fechaaux->getSqlServerSelect('op.fecha_salida_real', 'fecha_salida_sal') . "
						FROM isa_operaciones_cab oc, isa_operaciones_puertos op, isa_puertos pu
						WHERE oc.id_operacion = op.id_operacion
						AND op.parada = ( SELECT max(parada) FROM isa_operaciones_puertos p 
											WHERE p.id_operacion = oc.id_operacion)
						AND pu.id_puerto = op.id_puerto	
						AND oc.id_operacion = " . $operacionaux->getProperty('id_operacion');
			my $query				= Std::Query->new($conexionbd->conexion());
			my $puerto_salida_rec	= $query->queryrecord($queryst);
			#$Std::Config::debugging_digikol->ShowOnDebug('Consulta puerto salida: ' . $queryst . '	<br>');
			
			my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
			
			my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
									$operacionaux->getProperty('id_sucursal'),
									$arreglooperaciones->[$x_operaciones]{'id_cliente'});
									

			if (!$content)	{$content	= "Sin asignar";}
			if ( $salida eq 'EX')
				{
						$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $operacionaux->getProperty('id_operacion');
						$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $content;
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'nombre_cliente'} 			= $cliente_aux->getProperty('descripcion');
						$arreglo_listado->[$ind_ope]{'estado_operac'} 			= $operacionaux->getProperty('desc_estado_actual');
						$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $puerto_salida_rec->{'fecha_salida_sal'};
						$arreglo_listado->[$ind_ope]{'nom_puerto_ent'}			= $puerto_entrada_rec->{'nom_puerto_ent'} ;
					    $arreglo_listado->[$ind_ope]{'fecha_entrada'}			= $puerto_entrada_rec->{'fecha_entrada'};
					    $arreglo_listado->[$ind_ope]{'nom_puerto_sal'}			= $puerto_salida_rec->{'nom_puerto_sal'} ;
						$arreglo_listado->[$ind_ope]{'fecha_salida_sal'}		= $puerto_salida_rec->{'fecha_salida_sal'};
						$ind_ope++;
				}else{		
						$listado_html .= "<tr>\n";
				        #==== Detalle de la Columna Nro de Operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','suc_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna cliente
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','cliente_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna puerto entrada
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','puerto_entrada_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $puerto_entrada_rec->{'nom_puerto_ent'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna fecha entrada
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fec_entrada_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $puerto_entrada_rec->{'fecha_entrada'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna puerto salida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','puerto_salida__' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $puerto_salida_rec->{'nom_puerto_sal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Fecha Partida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_partida_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $puerto_salida_rec->{'fecha_salida_sal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Estado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','estado_ope_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $operacionaux->getProperty('desc_estado_actual'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
												
				       	#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						$listado_html .= "</tr>\n";		
				}        
			      

	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoViajesExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_suc');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			 
	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna puerto entrada
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto_ent');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna fecha_entrada
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_entrada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna puerto salida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto_sal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			

			#==== Pie de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_partida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna estado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_estado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        
	       	   
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

###########################################
# Listado de las Operaciones  a Liquidar - Listado BQL
###########################################
sub listoOperacionesBQL(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
 		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Operador
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operador');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Opera');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha de Partida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_partida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','ETS............');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cantidad de días desde la partida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cant_dias');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Q');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Comments
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comments');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comments');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Pendings
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_pendings');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Pending');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna pendientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_observ_extras');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Observaciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	
	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	my $pendings = "";
	my $queryprcs;
	my $prcs_imp;
	
	my $ind_ope	= 0;

	my $objProvBuque  = Ope::ProveedorBuque->new($conexionbd->conexion()) ; 
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
												$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		$fecha_partida      = $operacionaux->getFechaPartida();
		$pendings = "";
		
		
		## Me fijo si tiene pendientes PRCs
		my $queryst = "";
		if ( $operacionaux->getProperty('nro_ext_operacion'))
		{
			$queryst.=" SELECT * FROM dbo.FAdelProveePendingsxOpe('" . 
					$operacionaux->getProperty('nro_ext_operacion') . "')";
			my $querypendings		= Std::Query->new($conexionbd->conexion());
			
			$Std::Config::debugging_digikol->ShowOnDebug('SQL AdelProveePendingsxOpe: ' . $queryst . '<br>');
			$querypendings->querymultiple($queryst);
			my $arreglopendings		= $querypendings->getfilas();		   
			my $cantpendings		= $querypendings->getcantfilas();
			
			
			if ( $cantpendings > 0 ) {
				# Tengo pendings
				for ( my $i=0; $i < $cantpendings; $i++)
				{
					my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), 
												$arreglopendings->[$i]{'id_sucursal'});
					$pendings .= $sucursal_aux->getProperty('nombre_sucursal') . 
										" - " . $arreglopendings->[$i]{'NOM_PROVEE'} . " " ;
					### completo un array con los datos de los buques que tienen pendientes - MMQ 21102013
					if ( $arreglooperaciones->[$x_operaciones]{'cant_dias'} > 20)
					{
						$objProvBuque->addProveedorBuque(
										  $arreglopendings->[$i]{'id_sucursal'}
										, $sucursal_aux->getProperty('nombre_sucursal')										  
										, $arreglopendings->[$i]{'COD_PROVEE'}
										, $arreglopendings->[$i]{'NOM_PROVEE'}
										, $arreglooperaciones->[$x_operaciones]{'nombre_buque'}
										, $operacionaux->getProperty('nro_ext_operacion')
										, $fecha_partida
										, $arreglooperaciones->[$x_operaciones]{'cant_dias'}); 
					}	
					
				}
			}		
		}	
		
		if ( $salida eq 'EX')
				{
						$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
						$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $operacionaux->getProperty('id_operacion');
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $operacionaux->getProperty('nro_ext_operacion');
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'id_usuario_ope'} 			= $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'};
						$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $fecha_partida;
						$arreglo_listado->[$ind_ope]{'cant_dias'}				= $arreglooperaciones->[$x_operaciones]{'cant_dias'};
						$arreglo_listado->[$ind_ope]{'nombre_cliente'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_cliente'};
						$arreglo_listado->[$ind_ope]{'pendings'}	 			= $pendings;
						$arreglo_listado->[$ind_ope]{'observaciones'}	 		= $operacionaux->getProperty('pendiente');
						$ind_ope++;
				}else{		
						$listado_html .= "<tr>\n";
						
						
						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','sucursal_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna Nro de Operacion
						my $content = "";
						if ( !$operacionaux->getProperty('nro_ext_operacion'))
						{
							$content = "&nbsp";
						}	else{
							$content = $operacionaux->getProperty('nro_ext_operacion');
						}	
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Operador
						
						my $content_usu = "";
						if ( !$arreglooperaciones->[$x_operaciones]{'id_usuario_ope'})
						{
							$content_usu = "&nbsp";
						}	else{
							$content_usu = $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'};
						}	
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','operador_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content_usu);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();

						
						#==== Detalle de la Columna Fecha Partida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_partida_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $fecha_partida);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

				        #==== Detalle de la Columna Cantidad de dias
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','cantd_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'cant_dias'});
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna cliente
						my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
												$operacionaux->getProperty('id_sucursal'),
												$arreglooperaciones->[$x_operaciones]{'id_cliente'});
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','cliente_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna pendings
						my $content = "";
						if ( !$pendings)
						{
							$content = "&nbsp";
						}	else{
							$content = $pendings;
						}
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','pendings_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna observaciones
						my $content = "";
						if ( !$operacionaux->getProperty('pendiente'))
						{
							$content = "&nbsp";
						}	else{
							$content = $operacionaux->getProperty('pendiente');
						}
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','observaciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

			           	#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						$listado_html .= "</tr>\n";		
				}
		
	} # Fin del for de operaciones		
	
	

	if ( $salida eq 'MA') {
		# Envio el Mail. 
		# la funcion si tiene datos lo envia sino no . 
		$Std::Config::debugging_digikol->ShowOnDebug('  envio MAIL : ' . '<br>');
		$objProvBuque->mandoMailProveedores(); 
	}
	
	## 21102013
	
	## Tengo que armar el excel si existen proveedores con prcs pendientes.
	####
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoBQLExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Operador
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_operador');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_partida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna cant dias
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cant_dias');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna pendings
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_pendings');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
			#==== Pie de la Columna observaciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_observaciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

###########################################
# Listado de las Operaciones  Liquidados con Pendings - BCP
###########################################
sub listoOperacionesBCP(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Operador
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operador');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Opera');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Comments
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comments');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Pendings
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_pendings');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Pending');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
	}	
	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	my $pendings = "";
	my $queryprcs;
	my $prcs_imp;
	
	my $ind_ope	= 0;

	
	my $objProvBuque  = Ope::ProveedorBuque->new($conexionbd->conexion()) ; 
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		#my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
		##$fecha_partida      = $operacionaux->getFechaPartida();
		$pendings = "";
		
		
		## Me fijo si tiene pendientes PRCs
		my $queryst = "";
		if ( $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'})
		{
			$queryst.=" SELECT * FROM dbo.FAdelProveePendingsxOpe('" . 
									$arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'} . "')";
			$Std::Config::debugging_digikol->ShowOnDebug('  adelPRovePendigsxOpe: ' . $queryst . '<br>');
			
			my $querypendings		= Std::Query->new($conexionbd->conexion());
			$querypendings->querymultiple($queryst);
			my $arreglopendings		= $querypendings->getfilas();		   
			my $cantpendings		= $querypendings->getcantfilas();
			
			
			if ( $cantpendings > 0 ) 
			{
				my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
													$arreglooperaciones->[$x_operaciones]{'id_sucursal'},
													$arreglooperaciones->[$x_operaciones]{'id_cliente'});
				
				# Tengo pendings
				for ( my $i=0; $i < $cantpendings; $i++)
				{
					my $sucursal_pend = Ope::Sucursal->new($conexionbd->conexion(), $arreglopendings->[$i]{'id_sucursal'});
					$pendings .=  $sucursal_pend->getProperty('nombre_sucursal') . 
								" - " . $arreglopendings->[$i]{'NOM_PROVEE'} . " " ;
				}
					
				if ( $salida eq 'EX')
				{
						$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
						$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $arreglooperaciones->[$x_operaciones]{'id_operacion'};
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'id_usuario_ope'} 			= $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'};
						## por que tanto fecha_partida como cant_dias no están en el reporte de producción
						
						$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= 0;
						$arreglo_listado->[$ind_ope]{'cant_dias'}				= 0;
						$arreglo_listado->[$ind_ope]{'nombre_cliente'} 			= $cliente_aux->getProperty('descripcion');
						$arreglo_listado->[$ind_ope]{'pendings'}	 			= $pendings;
						$arreglo_listado->[$ind_ope]{'observaciones'}	 		= 0;
						$ind_ope++;
				}else{		
						$listado_html .= "<tr>\n";
						
						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','sucursal_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna Nro de Operacion
						my $content = "";
						if ( !$arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'})
						{
							$content = "&nbsp";
						}	else{
							$content = $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
						}	
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Operador
						
						my $content_usu = "";
						if ( !$arreglooperaciones->[$x_operaciones]{'id_usuario_ope'})
						{
							$content_usu = "&nbsp";
						}	else{
							$content_usu = $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'};
						}	
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','operador_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content_usu);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();

						
						
						#==== Detalle de la Columna cliente
						
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','cliente_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna pendings
						my $content = "";
						if ( !$pendings)
						{
							$content = "&nbsp";
						}	else{
							$content = $pendings;
						}
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','pendings_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						
				}
			} ## todas las operaciones listadas deben tener pendientes.
		} # cierre del if de operaciones. Todas las operaciones deben tener un nro.  externo de operación.
	} # Fin del for de operaciones		
	
	$Std::Config::debugging_digikol->ShowOnDebug('  salida: ' . $salida . '<br>');

	## Tengo que armar el excel si existen proveedores con prcs pendientes.
	####
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoBCPExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";

			
			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Operador
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_operador');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna pendings
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_pendings');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
			        
			#==== Detalle de la Columna Acciones
			# my $tag = Std::HTMLObject->new();
			# $tag->setproperty('tipo','celda');
			# $tag->setproperty('name','fin_acciones');
			# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			# $tag->setproperty('content','');
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			# $listado_html.=$tag->gethtml();
			# $listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
} ## Fin listado BCP

###########################################
# Listado de las Operaciones  Liquidadas - Listado BLIQ
###########################################
sub listoOperacionesBLIQ(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha de Partida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_partida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','ETS............');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha Submitted
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_submitted');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Submitted');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cantidad de días desde la partida
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cant_dias');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Q');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	
	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	
	my $ind_ope	= 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(),
						$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		$fecha_partida      = $operacionaux->getFechaPartida();
		
		
		if ( $salida eq 'EX')
		{
						$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
						$arreglo_listado->[$ind_ope]{'id_operacion'} 			= $operacionaux->getProperty('id_operacion');
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $operacionaux->getProperty('nro_ext_operacion');
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $fecha_partida;
						$arreglo_listado->[$ind_ope]{'fecha_submitted'}			= $arreglooperaciones->[$x_operaciones]{'fecha'};
						$arreglo_listado->[$ind_ope]{'cant_dias'}				= $arreglooperaciones->[$x_operaciones]{'cant_dias'};
						
						$ind_ope++;
		}else{		
						$listado_html .= "<tr>\n";
						
						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','suc_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna Nro de Operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Fecha Partida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_partida_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $fecha_partida);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna cliente
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_submitted_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'fecha'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

				        #==== Detalle de la Columna Cantidad de dias
				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','cantd_' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'cant_dias'});
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
						
						
			           	#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						$listado_html .= "</tr>\n";		
				}
		
	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoBLIQExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_partida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna fecha submitted
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_submitted');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna cant dias
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cant_dias');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}
sub imprimoListadoBQLExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	
	$file_name = "Buques_a_liquidar.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Buques_a_liquidar.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14);
	    $worksheet->set_column(1, 1, 35);
		$worksheet->set_column(2, 2, 20);
		$worksheet->set_column(3, 3, 12);
	    $worksheet->set_column(4, 4, 6);
	    $worksheet->set_column(5, 5, 60);
		$worksheet->set_column(6, 6, 35);
		$worksheet->set_column(7, 8, 40);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'SUCURSAL', 		$header);
		$worksheet->write($head_line, 1, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 2, 'BUQUE', 			$header);
		$worksheet->write($head_line, 3, 'OPERA',			$header);
		$worksheet->write($head_line, 4, 'ETS' , 			$header);
	    $worksheet->write($head_line, 5, 'Q', 				$header);
		$worksheet->write($head_line, 6, 'COMMENTS', 		$header);
		$worksheet->write($head_line, 7, 'PENDINGS', 		$header);	
		$worksheet->write($head_line, 8, 'OBSERVACIONES',	$header);		
		
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 	  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'cant_dias'},  		  	$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'nombre_cliente'},   	$f_text); 
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'pendings'}, 		  	$f_text); 		
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'observaciones'}, 	  	$f_text); 		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoBQLExcel

 sub imprimoListadoBCPExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	$file_name = "Buques_liquidadoscpendings.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Buques_con_pendings.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14);
	    $worksheet->set_column(1, 1, 35);
		$worksheet->set_column(2, 2, 20);
		$worksheet->set_column(3, 3, 60);
	    $worksheet->set_column(4, 4, 60);
	    
		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'SUCURSAL', 		$header);
		$worksheet->write($head_line, 1, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 2, 'BUQUE', 			$header);
		$worksheet->write($head_line, 3, 'OPERA',			$header);
		$worksheet->write($head_line, 4, 'COMMENTS', 		$header);
		$worksheet->write($head_line, 5, 'PENDINGS', 		$header);	
		
		
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 	  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'nombre_cliente'},   	$f_text); 
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'pendings'}, 		  	$f_text); 		
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoBCPExcel

 sub imprimoListadoBLIQExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Buques_Liquidados.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Buques_Liquidados.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14); # ope
	    $worksheet->set_column(1, 1, 35); # Buque
		$worksheet->set_column(2, 3, 14);
		$worksheet->set_column(4, 4, 15);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'SUCURSAL', 		$header);
		$worksheet->write($head_line, 1, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 2, 'BUQUE', 			$header);
		$worksheet->write($head_line, 3, 'ETS' , 			$header);
	    $worksheet->write($head_line, 4, 'SUBMITTED',		$header);
		$worksheet->write($head_line, 5, 'DIFERENCIA', 		$header);
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'} , 	$f_text);
	    $worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    	$f_date);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_submitted'}, 	  	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'cant_dias'},  		  	$f_text);
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoBLIQExcel

sub imprimoListadoResumenExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ResumenFinanciero.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarResumenFinanciero.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 3, 20);
		$worksheet->set_column(4, 4, 20);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		
	 	$worksheet->write($head_line, 0, 'SUCURSAL', 		$header);	
		$worksheet->write($head_line, 1, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 2, 'BUQUE', 			$header);
		$worksheet->write($head_line, 3, 'CLIENTE',			$header);
		$worksheet->write($head_line, 4, 'AJUSTE',			$header);
		$worksheet->write($head_line, 5, 'FECHA_AJUSTE',			$header);
		$worksheet->write($head_line, 6, 'OPERADOR',			$header);
		$worksheet->write($head_line, 7, 'ETS' , 			$header);
	    $worksheet->write($head_line, 8, 'PROFORMADO', 		$header);
		$worksheet->write($head_line, 9, 'AJUSTADO', 		$header);
		$worksheet->write($head_line, 10, 'FONDOS', 			$header);
		$worksheet->write($head_line, 11, 'SALDO', 			$header);
		$worksheet->write($head_line, 12, '% RECIBIDO', 	$header);
	    $worksheet->write($head_line, 13, 'ESTADO', 			$header);
	    $worksheet->write($head_line, 14, 'FACT_PROVEEDORES', $header);
		$worksheet->write($head_line, 15, 'FACTURADO ISA', 	$header);
		$worksheet->write($head_line, 16, 'OBSERVACIONES', 	$header);
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'} , 	$f_text);
	    $worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'nombre_cliente'}, 	  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'prof_ajustado'}, 		  	$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'fecha_ajustado'}, 	  	$f_date);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 		  		$f_text);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    		$f_date);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'tot_proformado'},    	$f_price);
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'tot_ajustado'},    		$f_price); 				
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'tot_adel_cli'},    			$f_price); 				
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'saldo'},    				$f_price); 
		$worksheet->write($rec_line,12, $arreglo_listado->[$x_operaciones]{'porrec'},    				$f_price); 
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'estado_operac'}, 	  	$f_text);
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'tot_proveedores'},    $f_price); 				
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'tot_facturadoacli'},    $f_price); 
		$worksheet->write($rec_line, 16, $arreglo_listado->[$x_operaciones]{'observaciones'},    	$f_text); 
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos


 sub imprimoListadoViajesExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Viajes.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Viajes.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 3, 20);
		$worksheet->set_column(4, 4, 20);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	 		
		$worksheet->write($head_line, 0, 'OPERACION', 		$header);
		$worksheet->write($head_line, 1, 'SUCURSAL', 		$header);
		$worksheet->write($head_line, 2, 'BUQUE', 			$header);
		$worksheet->write($head_line, 3, 'CLIENTE',			$header);
		$worksheet->write($head_line, 4, 'PUERTO ENTRADA',			$header);
		$worksheet->write($head_line, 5, 'FECHA_ENTRADA',			$header);
		$worksheet->write($head_line, 6, 'PUERTO SALIDA',			$header);
		$worksheet->write($head_line, 7, 'FECHA SALIDA' , 			$header);
	    $worksheet->write($head_line, 8, 'ESTADO', 		$header);
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'nombre_cliente'}, 	  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'nom_puerto_ent'},	  	$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'fecha_entrada'}, 	  	$f_date);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'nom_puerto_sal'},  		$f_text);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'fecha_salida_sal'},	  	$f_date);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'estado_operac'}, 	  	$f_text);
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } 
 # Fin Funcion  excel viajes

 sub imprimoListadoPuertosExcel{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "OperacionesPuertos.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarOperacionesPuertos.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 32);
	$worksheet->set_column(1, 1, 68);
	$worksheet->set_column(2, 4, 15);
	$worksheet->set_column(5, 11, 15);
	$worksheet->set_column(12, 13, 50);

	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');

    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(12);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

	# Create a format for the stock price
    my $formato_texto = $workbook->add_format();
	$formato_texto->set_bold();
    $formato_texto->set_size(12);
    $formato_texto->set_align('left');
	$formato_texto->set_border(1);
	$formato_texto->set_border_color('black');

    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(12);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
		# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(12);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
		
	## Inserto logo de ISA
	$worksheet->insert_image('A1', 'G:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
	my $cliente_ant = -1;
	my $head_line = 7;
		
	$worksheet->write($head_line, 0, 'DATE: '	   , $header);
	$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
	$worksheet->write($head_line, 2,  ""  , $header);
	$worksheet->write($head_line, 3,  ""  , $header);
	$worksheet->write($head_line, 4,  ""  , $header);
	
	$head_line += 2;	
	my $v_estado = "";
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		if ( $cliente_ant ne $arreglo_listado->[$x_operaciones]{'nombre_cliente'} ){
			if ( $cliente_ant ne -1){
				$head_line = $head_line + 2;
			}	
			$worksheet->write($head_line, 0, 'CLIENT: '						   ,$header);
			$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_cliente'}  ,$header);
			$worksheet->write($head_line, 2, " "  ,$header);
			$worksheet->write($head_line, 3, " "  ,$header);
			$worksheet->write($head_line, 4, " "  ,$header);
						
			$head_line = $head_line + 1;
		
			$worksheet->write($head_line, 0, 'VESSEL',		$header);
			$worksheet->write($head_line, 1, 'PORTS', 		$header);
			$worksheet->write($head_line, 2, 'STATUS',		$header);
			$worksheet->write($head_line, 3, 'ARRIVAL' ,	$header);
			$worksheet->write($head_line, 4, 'DEPARTURE' ,	$header);
	    
			$cliente_ant = $arreglo_listado->[$x_operaciones]{'nombre_cliente'};
			$head_line = $head_line + 1;	
		}
		# Armo Linea
		$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
		$worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'puerto'}, 	  			$f_text);
		if ( $arreglo_listado->[$x_operaciones]{'estado_operac'} eq 'Submitted' )
		{
			$v_estado ="FDA SENT";
		}else{
			$v_estado ="IN PROCESS";
		}	
		$worksheet->write($head_line, 2, $v_estado, 	  	$f_text);
		$worksheet->write($head_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_desde'}, 	 	 	$f_date);
		$worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_hasta'}, 	  		$f_date);
		
		$head_line += 1;
		} # Fin del detalle de movimientos
		
	$head_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisGerenciales.cgi - listado Puertos\n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub armoEncabezadoTablaProfits{

	my $listado_html	= shift;
	
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Facturación de Proveedores
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fact_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact.Proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Facturación a clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fact_clientes');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact.Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Profit Estimado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Profit_estimado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Estimado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    #==== Header de la Columna Profit Real
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_profit_real');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Real');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	return $listado_html;
	
}

sub armoEncabezadoTablaFinanciero{

	my $listado_html	= shift;
	
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fechap');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Partida');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Proforma Ajustada
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_prof_ajustada');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajustado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Profit Estimado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Profit_estimado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Estimado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna Adelanto a clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_adel_clientes');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adel de Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Pagos Realizados
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pagos_realizados');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos Realizados');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Pagos Realizados
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pagos_realizados_a_cta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos a Cta');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Crédito
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_credito');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Crédito');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Deuda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_deuda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Deuda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	return $listado_html;
	
}

sub armoEncabezadoTablaGanancias{

	my $listado_html	= shift;
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_creditos_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Creditos Proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	
	return $listado_html;
	
}

sub armoEncabezadoReporteProfitsExcel{

	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=profits.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . " PROFITS POR OPERACION "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
	$txt_encabezado .= "Sucursal"	          		. $p_sep_campo ;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Facturación Proveedores"   	. $p_sep_campo ;
	$txt_encabezado .= "Facturación Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Total Profit Estimado"      . $p_sep_campo ;
	$txt_encabezado .= "Total Profit Real"        	. $p_sep_campo ;
	
	return $txt_encabezado;		
}

sub armoEncabezadoReporteFinancieroExcel{

	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=financiero.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . " REPORTE FINANCIERO "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
	$txt_encabezado .= "Sucursal"	      		    . $p_sep_campo ;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"	                . $p_sep_campo ;
	$txt_encabezado .= "Fecha Partida"	            . $p_sep_campo ;
	$txt_encabezado .= "Estado"	                    . $p_sep_campo ;
	$txt_encabezado .= "Proforma Ajustada"   	. $p_sep_campo ;
	$txt_encabezado .= "Total Profit Estimado"	    . $p_sep_campo ;
	$txt_encabezado .= "Adelanto Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Pagos Realizados"      		. $p_sep_campo ;
	$txt_encabezado .= "Pagos a Cuenta"      		. $p_sep_campo ;
	$txt_encabezado .= "Crédito"      		. $p_sep_campo ;
	$txt_encabezado .= "Deuda"      		. $p_sep_campo ;
	
	return $txt_encabezado;		
# Fin armoEncabezadoReporteFinancieroExcel	
}


sub listoOperacionesGanancias(){

    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $listado_html 	= "";
	my $numero          = "";
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	    
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
						$arreglooperaciones->[$x_operaciones]{'id_operacion'});        
		$listado_html .= "<table cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Sucursal: ' . $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación: ' . $operacionaux->getProperty('nro_ext_operacion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		
		#==== Header de la Columna Creditos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_creditos_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Creditos Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr><tr><td>\n";
			
		### Esta función arma un listado con todas las NCs que están asociadas a la operación. 	
		### No se fijan si están imputadas.
		$listado_html .= $operacionaux->VerNCS();
				
		# Calculo importe total de NCS a proveedores imputadas a las facturas de proveedores.
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteNCSxOperacion(" . 
						$arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_ncs ";
		
		my $queryncs	= Std::Query->new($conexionbd->conexion());
		my $ncs_importe	= $queryncs->queryrecord($queryst);
		
		# Calculo el total de NCs no imputadas ( las NCs no están asociadas a ninguna factura de proveedor. )
		$queryst =" SELECT dbo.FGetImporteNCSinImputarxOperacion(" .
						$arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_ncsinimp ";
		my $queryncs				= Std::Query->new($conexionbd->conexion());
		my $ncsinimputar_importe	= $queryncs->queryrecord($queryst);
		
		
		$listado_html .= "</td></tr><tr><td>\n";
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		# Calculo el fee liquidado a clientes....con el item especial AGENCY FEE
		my $importe_fee_liquidado_clientes = $operacionaux->GetImporteFeeLiquidado();
		
		# Calculo el fee de los proveedores.....
		$queryst =" SELECT dbo.FGetImporteFeeProveexOperacion(" . 
								$arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_factura ";
		
		my $queryfees	= Std::Query->new($conexionbd->conexion());
		my $fee_importe	= $queryfees->queryrecord($queryst);
		
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Fee a clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Liquidado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee proveedores
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee Ganancia
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_gan');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Ganancia');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		$numero = Std::Numero->new($importe_fee_liquidado_clientes);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_a_clientes' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		
		$numero = Std::Numero->new($fee_importe->{'total_factura'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_provee' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $dif_fee	= $importe_fee_liquidado_clientes - $fee_importe->{'total_factura'};
		$numero = Std::Numero->new($dif_fee);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_ganancia' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		# Calculo el miscelaneous liquidado a clientes....
		my $importe_misc_liquidado_clientes = $operacionaux->GetImporteMiscLiquidado(
									$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
		# Calculo el miscelaneous de los proveedores.....
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteMiscProveexOperacion(" .
							$arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_misc";
		
		my $querymisc	= Std::Query->new($conexionbd->conexion());
		my $misc_importe	= $querymisc->queryrecord($queryst);
		
		#==== Header de la Columna Misc a clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Liquidado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Misc proveedores
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee Ganancia
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_gan');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Ganancia');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		$numero = Std::Numero->new($importe_misc_liquidado_clientes);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_a_clientes' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		
		$numero = Std::Numero->new($misc_importe->{'total_misc'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_provee' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $dif_miscelaneous = $importe_misc_liquidado_clientes - $misc_importe->{'total_misc'};
		$numero = Std::Numero->new($dif_miscelaneous);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_ganancia' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Subtotal
		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_subtotal');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		 $tag->setproperty('content','Subtotal');
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		 
		 my $subtotal	= $ncs_importe->{'total_ncs'} + $ncsinimputar_importe->{'total_ncsinimp'} +$dif_miscelaneous + $dif_fee;
		 $numero = Std::Numero->new($subtotal);
		 my $content	= $numero->FormatoNumero('MONEDA');

		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_importe_subtotal');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content',$content);
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		$listado_html .= "</tr><tr>\n";
		
		#==== Header de la Columna Creditos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_creditos_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Creditos Clientes');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		$listado_html .= "</tr><tr><td>\n";
			
		$listado_html 			.= $operacionaux->VerNCClientes();
		my $total_ncs_cliente	 = $operacionaux->GetImporteNCClientes();
		$listado_html .= "</td>\n";
		
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Subtotal
		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_total');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		 $tag->setproperty('content','TOTAL PROFIT FINAL');
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		 
		 my $total = $subtotal - $total_ncs_cliente;
		  $numero = Std::Numero->new($total);
		 my $content	= $numero->FormatoNumero('MONEDA');

		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_importe_total');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content',$content);
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		$listado_html .= "</tr>\n";
	}
# Ciclo de operaciones
		

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 $listado_html .= "<tr>\n";	
		
	
	if ($cantoperaciones == 0)
		{$listado_html = "No hay Operaciones.";}
	else
		{$listado_html .= "<tr>\n";}
	
	$listado_html .= "</table>\n";		
	return $listado_html;
    
# Fin listoOperacionesGanancias    
}
sub listoOperacionesFinanciero(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		="";		
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteFinancieroExcel($sep_campo, $sep_registro );
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaFinanciero($listado_html);
	}    
	
    
	my $op_totales          	= "";
	my $numero              	= "";
	my $tot_profits_estimados   	= 0;
	my $tot_pagos_realizados    	= 0;
	my $tot_pagos_realizados_a_cta		= 0;
	my $importe_adelantado_tot	= 0;
	my $tot_ajustado		= 0;
	my $tot_adel_clientes		= 0;
	my $tot_creditos		= 0;
	my $tot_deuda			= 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
										$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		my $fecha_partida      	= $operacionaux->getFechaPartida();
		my $estado_operacion	= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
				
	        my $queryst = "";
                $queryst.=" SELECT  * ";
	        $queryst.=" FROM isa_totales_operaciones";
	        $queryst.=" WHERE 1=1 ";
	        $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	        my $query		= Std::Query->new($conexionbd->conexion());
		my $totales_opeaux	= $query->queryrecord($queryst);

		my $totalAjustado 		= $totales_opeaux->{'tot_ajustado'}; 
		my $profitEstimado 		= $operacionaux->getProperty('profit_estimado');
		my $adel_clientes		= $totales_opeaux->{'tot_adel_cli'};
		my $pagos_realizados	= $totales_opeaux->{'tot_ops'};
		my $pagos_a_cta			= $totales_opeaux->{'tot_opsacta'};
		my $credito				= $totalAjustado - $adel_clientes;
		my $deuda				= $pagos_realizados + $pagos_a_cta + $profitEstimado - $totalAjustado;
					
				
		# Acumuladores ...
		$tot_ajustado 				= $tot_ajustado + $totalAjustado; 
		$tot_adel_clientes 			= $tot_adel_clientes + $adel_clientes; 
		$tot_profits_estimados 		= $tot_profits_estimados + $profitEstimado; 
		$tot_pagos_realizados 		= $tot_pagos_realizados + $pagos_realizados; 
		$tot_pagos_realizados_a_cta = $tot_pagos_realizados_a_cta + $pagos_a_cta; 
		$tot_creditos 				= $tot_creditos + $credito;
		$tot_deuda					= $tot_deuda	+ $deuda;
		
		my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
										$arreglooperaciones->[$x_operaciones]{'id_sucursal'},
										$arreglooperaciones->[$x_operaciones]{'id_cliente'});
		
		if ( $forminput->getfield('salida') eq 'EX' ){
			$listado_html .= &imprimoDetalleFinancieroExcel( 
									 $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'},
									 $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'},
									 $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ,
									 $cliente_aux->getProperty('descripcion'),
									 $fecha_partida,
									 $estado_operacion,
									 $totalAjustado,
									 $profitEstimado,
									 $adel_clientes,
									 $pagos_realizados,
									 $pagos_a_cta,
									 $credito,
									 $deuda,	
									 $sep_campo,
									 $sep_registro );
		}else{									 
			 $listado_html .= "<tr>\n";
			 
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','suc_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Nro de Operacion
			my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
			if (!$content)
				{$content	= "Sin asignar";}
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		    
			#==== Detalle de la Columna Cliente
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cliente_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fechap_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$fecha_partida);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$estado_operacion);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
	        #==== Detalle de la Columna Total Proforma Ajustada
		    $numero = Std::Numero->new($totalAjustado);
		    my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_ajustado' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		        
		    #==== Detalle de la Columna Total Profit estimado
		    $numero = Std::Numero->new($profitEstimado);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_profit_estimado' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Total Factura de Clientes
			$numero = Std::Numero->new($adel_clientes);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_adel_clientes' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				        
			#==== Detalle de la Columna Total OPS
			$numero = Std::Numero->new($pagos_realizados);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_pagos_a_prov' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Total OPS a CTA
			$numero = Std::Numero->new($pagos_a_cta);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_a_ctaprov_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Créditos
			$numero = Std::Numero->new($credito);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_creditos' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Créditos
			$numero = Std::Numero->new($deuda);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_deuda' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				        
										
		        #==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$operacionaux->getBotonera());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();			 	
		}

	}	

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";	
		
	
		if ($cantoperaciones == 0)
			{$listado_html = "No hay Operaciones.";}
		else
		{ 	
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_suc');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna fecha_partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fechap');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Estado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_estado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Ajustado
			my $content="";
			my $numero = Std::Numero->new($tot_ajustado);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_ajustado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Profit Estimado
			my $content="";
			my $numero = Std::Numero->new($tot_profits_estimados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_estimados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Adel de Clientes
			my $content="";
			my $numero = Std::Numero->new($tot_adel_clientes);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_adel_clientes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Pagos Realizados
			my $content="";
			my $numero = Std::Numero->new($tot_pagos_realizados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_adel_pagos_realizados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Pagos Realizados a cta
			my $content="";
			my $numero = Std::Numero->new($tot_pagos_realizados_a_cta);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_pagos_realizados_a_cta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Creditos
			my $content="";
			my $numero = Std::Numero->new($tot_creditos);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_credito');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Deuda
			my $content="";
			my $numero = Std::Numero->new($tot_deuda);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_deuda');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();


	        
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		   $listado_html .= "</tr>\n";
		}	
		$listado_html .= "</table>\n";		
	}	
	return $listado_html;
    
# Fin listoOperacionesFinanciero    
}

sub listoOperacionesProfits(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		="";		
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteProfitsExcel($sep_campo, $sep_registro );
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaProfits($listado_html);
	}    
	
    
	my $op_totales          	= "";
	my $numero              	= "";
	my $tot_profits_estimados   = 0;
	my $tot_profits_reales	    = 0;
	my $importe_adelantado_tot 	= 0;
	my $tot_fact_provee			= 0;
	my $tot_fact_clientes		= 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
							$arreglooperaciones->[$x_operaciones]{'id_operacion'});
	
	            my $queryst = "";
                $queryst.=" SELECT  * ";
	            $queryst.=" FROM isa_totales_operaciones";
	            $queryst.=" WHERE 1=1 ";
	            $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	            my $query		= Std::Query->new($conexionbd->conexion());
			    my $totales_opeaux	= $query->queryrecord($queryst);

		        my $totalFacturasxOpe = $totales_opeaux->{'tot_proveedores'} - $totales_opeaux->{'tot_ncs'};				
				my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion());
				# No voy a tomar más los commprobantes a clientes de lo aplicado a las preliquidaciones, los voy a tomar directamente de tango  a pedido del cliente
				#my $totalFacturadoClientes	= $preliqaux->getImporteComprobantesAplicados($operacionaux->getProperty('id_operacion'));
				# my $totalFacturadoClientes = $preliqaux->getImporteComprobantesAplicadosenTango(
											# $operacionaux->getProperty('nro_ext_operacion'), 
											# $operacionaux->getProperty('id_sucursal'));
				$queryst=" SELECT  dbo.FGetImporteComprobantesEmitidosxOpe('" . 
											 $operacionaux->getProperty('nro_ext_operacion') . 
											 "') as total_facturado ";
				my $facturadoaux			= $query->queryrecord($queryst);
		        my $totalFacturadoClientes 	= $facturadoaux->{'total_facturado'};							 
											
				my $profitEstimado = $operacionaux->getProperty('profit_estimado');
				my $profitReal =  $totalFacturadoClientes - $totalFacturasxOpe;
				
				# Acumuladores ...
				$tot_fact_provee = $tot_fact_provee + $totalFacturasxOpe; 
				$tot_fact_clientes = $tot_fact_clientes + $totalFacturadoClientes; 
				$tot_profits_estimados = $tot_profits_estimados + $profitEstimado; 
				$tot_profits_reales = $tot_profits_reales + $profitReal; 
				
				if ( $forminput->getfield('salida') eq 'EX' ){
						$listado_html .= &imprimoDetalleProfitsExcel( 
													$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'},			
													$arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'},
													 $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ,
													 $totalFacturasxOpe,
													 $totalFacturadoClientes,
													 $profitEstimado,
													 $profitReal,
													 $sep_campo,
													 $sep_registro );
				}else{									 
						 $listado_html .= "<tr>\n";
						 
						#==== Detalle de la Columna Sucursal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','sucursal_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Nro de Operacion
						my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
						if (!$content)
							{$content	= "Sin asignar";}
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
		    
		               #==== Detalle de la Columna Total Factura de proveedores
				        $numero = Std::Numero->new($totalFacturasxOpe);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_facturas_provee' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
		        
						#==== Detalle de la Columna Total Factura de Clientes
				        $numero = Std::Numero->new($totalFacturadoClientes);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_facturas_clientes' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        
						#==== Detalle de la Columna Total Profit estimado
		                $numero = Std::Numero->new($profitEstimado);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_profit_estimado' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        
						#==== Detalle de la Columna Total Profit Real
		                $numero = Std::Numero->new($profitReal);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_profit_real' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        				
		        		#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();			 	
					}

	}	

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
	
		if ($cantoperaciones == 0)
			{$listado_html = "No hay Operaciones.";}
		else
		{ 	
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_suc');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','Totales');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Nro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nro');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			
	        #==== Pie de la Columna Facturas de Proveedores
			my $content="";
			my $numero = Std::Numero->new($tot_fact_provee);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_provee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();


	        #==== Pie de la Columna Facturas de Clientes
			my $content="";
			my $numero = Std::Numero->new($tot_fact_clientes);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_clientes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Profit Estimado
			my $content="";
			my $numero = Std::Numero->new($tot_profits_estimados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_estimados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        
	        #==== Pie de la Columna Profit Real
			my $content="";
			my $numero = Std::Numero->new($tot_profits_reales);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_reales');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		   $listado_html .= "</tr>\n";
		}	
		$listado_html .= "</table>\n";		
	}	
	return $listado_html;
    
    
}

sub imprimoDetalleProfitsExcel(){
		my $nombre_sucursal = shift;
		my $nro_operacion	= shift;
		my $nombre_buque	= shift;
		my $totalfacturasProve	= shift;
		my $totalfacturascliente	= shift;
		my $profitEstimado		= shift;
		my $profitReal			= shift;
		my $sep_campo			= shift;
		my $sep_registro		= shift;

		my $txt_detalle = "";

		my $numero = Std::Numero->new($totalfacturasProve);
		my $t_facturasProve = $numero->FormatoNumero('decimal');    

		$numero = Std::Numero->new($totalfacturascliente);
		my $t_facturasCliente = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($profitEstimado);
		my $t_profitestimado = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($profitReal);
		my $t_profitreal = $numero->FormatoNumero('decimal'); 	  


		$txt_detalle   .= $sep_registro;
		$txt_detalle	.= $nombre_sucursal     . $sep_campo;
   	    $txt_detalle	.= $nro_operacion     . $sep_campo;
   	    $txt_detalle	.= $nombre_buque          . $sep_campo;
   	  	
		$txt_detalle	.= $t_facturasProve        . $sep_campo;
		$txt_detalle	.= $t_facturasCliente      . $sep_campo;
		$txt_detalle	.= $t_profitestimado       . $sep_campo;
		$txt_detalle	.= $t_profitreal           . $sep_campo;
    	
    return $txt_detalle;
													
}

sub imprimoDetalleFinancieroExcel(){
		my $nombre_sucursal		= shift;
		my $nro_operacion		= shift;
		my $nombre_buque		= shift;
		my $cliente_inicial		= shift;
		my $fecha_partida		= shift;
		my $estado_operacion	= shift;
		my $totalAjustado		= shift;
		my $profitEstimado		= shift;
		my $totaladelcliente	= shift;
		my $pagosrealizados		= shift;
		my $pagos_a_cta			= shift;
		my $credito				= shift;
		my $deuda				= shift;
		my $sep_campo			= shift;
		my $sep_registro		= shift;

		my $txt_detalle = "";

		my $numero = Std::Numero->new($totalAjustado);
		my $t_ajustado = $numero->FormatoNumero('decimal');    

		$numero = Std::Numero->new($totaladelcliente);
		my $t_adelcliente = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($pagosrealizados);
		my $t_pagosrealizados = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($pagos_a_cta);
		my $t_pagosrealizados_a_cta = $numero->FormatoNumero('decimal'); 	  
	
		$numero = Std::Numero->new($profitEstimado);
		my $t_profitestimado = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($credito);
		my $t_credito = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($deuda);
		my $t_deuda = $numero->FormatoNumero('decimal'); 	  
		
		
		$txt_detalle   .= $sep_registro;
		 
		$txt_detalle	.= $nombre_sucursal		   		. $sep_campo; 
   	    $txt_detalle	.= $nro_operacion  		   		. $sep_campo;
   	    $txt_detalle	.= $nombre_buque        	  	. $sep_campo;
   	  	$txt_detalle	.= $cliente_inicial        	  	. $sep_campo;
		$txt_detalle	.= $fecha_partida        	  	. $sep_campo;
		$txt_detalle	.= $estado_operacion          	. $sep_campo;
		
		$txt_detalle	.= $t_ajustado        		. $sep_campo;
		$txt_detalle	.= $t_profitestimado           	. $sep_campo;
		$txt_detalle	.= $t_adelcliente      			. $sep_campo;
		$txt_detalle	.= $t_pagosrealizados       	. $sep_campo;
		$txt_detalle	.= $t_pagosrealizados_a_cta    	. $sep_campo;
		$txt_detalle	.= $t_credito       	. $sep_campo;
		$txt_detalle	.= $t_deuda       	. $sep_campo;
    	
    return $txt_detalle;
													
}

###########################################
# Listado Completo de las Operaciones
###########################################
sub listoOperacionesconliquidaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $tipo_salida         = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    
    if ( $tipo_salida eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteLiquidadoExcel($sep_campo, $sep_registro);
	}    
	else {    
	    # Imprime el tabla en pantalla
	    $listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	    $listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaLiquidado($listado_html);
	}
	    
	my $numero              = "";
	my $tot_adel_cli        = 0;
	my $tot_liquidado       = 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
							$arreglooperaciones->[$x_operaciones]{'id_operacion'});
	
				
                # ABRO CURSOR DE LIQUIDACIONES
                my $queryst = "";
                $queryst.=" SELECT  pc.id_cliente , cli.desc_cliente descripcion";
	            $queryst.=" 	   , sum (( CASE ft.t_comp WHEN 'N/C' THEN ft.unidades *(-1) ELSE ft.unidades END ) ) monto "; 
	            $queryst.=" FROM isa_recibos_tango   ft "; 
	            $queryst.="     ,isa_preliquidaciones_comprobantes pcbtes "; 
	            $queryst.="     ,isa_preliquidaciones_cab pc "; 
	            $queryst.="     ,isa_clientes_tango cli "; 
	            $queryst.=" WHERE 1=1 "; 
	            $queryst.=" AND ft.t_comp  = pcbtes.tipo_comp COLLATE Latin1_General_BIN "; 
	            $queryst.=" AND ft.n_comp  = pcbtes.nro_comp COLLATE Latin1_General_BIN "; 
	            $queryst.=" AND pcbtes.id_preliquidacion = pc.id_preliquidacion "; 
	            $queryst.=" AND pc.id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            $queryst.=" AND pc.id_cliente   = cli." . $Tango::Config::campo_id_cliente . " " ; 
                $queryst.=" GROUP BY id_cliente , cli.desc_cliente "; 
		        $queryst.=" ORDER BY id_cliente  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query liq : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arregloliqxope	= $query->getfilas();		   
	            my $cantliqxope		= $query->getcantfilas();
	
                # ABRO CURSOR DE ANTICIPOS
                $queryst = "";
                $queryst.=" SELECT  cli." . $Tango::Config::campo_id_cliente . " id_cliente, cli.desc_cliente descripcion"; 
                $queryst.=" 	   , sum(ft.unidades ) monto "; 
                $queryst.=" FROM isa_recibos_tango   ft "; 
                $queryst.="     ,isa_comprobantes_aplicados pcbtes ";
                $queryst.="     ,isa_clientes_tango cli "; 
                $queryst.=" WHERE 1=1 "; 
                $queryst.=" AND ft.t_comp  = pcbtes.t_comp COLLATE Latin1_General_BIN ";
                $queryst.=" AND ft.n_comp  = pcbtes.nro_comp COLLATE Latin1_General_BIN ";
                $queryst.=" AND pcbtes.id_operacion = " . $operacionaux->getProperty('id_operacion') ;
                $queryst.=" AND ft.cod_client   = cli.cod_client "; 
                $queryst.=" GROUP BY cli." . $Tango::Config::campo_id_cliente . " , cli.desc_cliente";
                $queryst.=" ORDER BY id_cliente  ";
		            
	            $Std::Config::debugging_digikol->ShowOnDebug('Query ant : ' . $queryst . '  <br>');                             
	            $query->querymultiple($queryst);
			    my $arregloantxope	= $query->getfilas();		   
	            my $cantantxope		= $query->getcantfilas();

                $Std::Config::debugging_digikol->ShowOnDebug('Cantliqxope : ' . $cantliqxope . '  <br>');                         
                $Std::Config::debugging_digikol->ShowOnDebug('Cantantxope : ' . $cantantxope . '  <br>');                         
	
	            my $primer_ciclo = 1;
	            my $x_antxope=0;
	            my $x_liqxope=0;
	            my $ant_id_cliente = "";
	            my $liq_id_cliente = "";

	            my $monto_ant = 0;
	            my $monto_liq = 0;
	            my $fin       = 1; 
	            my $desc_cliente = "";
	            for (my $i=0; 1 eq $fin ; $i++ )
	            {
    	        	$Std::Config::debugging_digikol->ShowOnDebug('ITERACION : ' . $i . '  <br>');                         
    	        	
	                # Seteo variables de cliente actual
	                $ant_id_cliente = $arregloantxope->[$x_antxope]{'id_cliente'};
	                $liq_id_cliente = $arregloliqxope->[$x_liqxope]{'id_cliente'};
                    
                    $Std::Config::debugging_digikol->ShowOnDebug('ANT ID CLI : ' . $ant_id_cliente . '  <br>');                         
    	        	$Std::Config::debugging_digikol->ShowOnDebug('LIQ ID CLI : ' . $liq_id_cliente . '  <br>');                         
       
	                    
                    # Obtengo los valores de Monto Liquidado y Monto Anticipo
                    
                    if ($ant_id_cliente eq $liq_id_cliente ) {
	                    $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
	                    $monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                    $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                    # Avanzo mientras no sea el ultimo
	                    if ($x_liqxope < $cantliqxope) {
	                        $x_liqxope++;
	                    }
	                    if ($x_antxope < $cantantxope) {
	                        $x_antxope++;
	                    }
	                    
	                    $Std::Config::debugging_digikol->ShowOnDebug('Cliente : ' . $arregloantxope->[$x_antxope]{'descripcion'} . '  <br>');	                
	                    
                    } elsif ($ant_id_cliente > $liq_id_cliente ) {
                        $Std::Config::debugging_digikol->ShowOnDebug('Entro por anticipo > a liquidado  <br>');	  
                        if (!$liq_id_cliente){              
                            $Std::Config::debugging_digikol->ShowOnDebug('No existe cliente...  <br>');
                            $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
	                        $monto_liq = 0;
	                        $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_antxope < $cantantxope) {
	                            $x_antxope++;
	                        }
	                    }else{       	  
	                        $monto_ant = 0;
	                        $monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                        $desc_cliente = $arregloliqxope->[$x_liqxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_liqxope < $cantliqxope) {
	                            $x_liqxope++;
	                        }
                        }
	                    
                    } elsif ($ant_id_cliente < $liq_id_cliente ) {
							if (!$ant_id_cliente){              
                            	$Std::Config::debugging_digikol->ShowOnDebug('No existe cliente de anticipo...  <br>');
                            	$monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                        $monto_ant = 0;
	                        $desc_cliente = $arregloliqxope->[$x_liqxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_liqxope < $cantliqxope) {
	                            $x_liqxope++;
	                        }
			    }else{	
		                    $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
		                    $monto_liq = 0;
	        	            $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                	    # Avanzo mientras no sea el ultimo
	                    		if ($x_antxope < $cantantxope) {
	                        	$x_antxope++;
	                    		}
                    		}
	                    
                    }
                    
                    if ( $tipo_salida eq 'EX' ){
                        $listado_html .= & armoDetalleLiquidaciones(  $sep_campo, $sep_registro, $i,
                                                                    $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'}, 
                                                                    $arreglooperaciones->[$x_operaciones]{'nombre_buque'},
                                                                    $desc_cliente,
                                                                    $monto_ant,
                                                                    $monto_liq );
                    }else{                                                                  
                        # Armo la linea e imprimo. 
    	                $listado_html .= "<tr>\n";
    
                            #==== Detalle de la Columna Nro de Operacion
    				        my $content_nro_ope	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
    				        if (!$content_nro_ope)
    				            {$content_nro_ope	= "Sin asignar";}
    
                            my $content_buque = $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
                            my $content_acciones = "&nbsp";
                        
                            if ( $i  ne 0 ){
    		                        $content_nro_ope = "&nbsp";
    		                         $content_buque   = "&nbsp";
    		                }           
    				        my $tag = Std::HTMLObject->new();	
    				        $tag->setproperty('tipo','celda');
    				        $tag->setproperty('name','nro_' . $x_operaciones);
    				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
    				        $tag->setproperty('content',$content_nro_ope);
    				        my $atributos=undef;
    				        $tag->setproperty('atributos',$atributos);
    				        $listado_html.=$tag->gethtml();
    
    				        #==== Detalle de la Columna Buque
    				        my $tag = Std::HTMLObject->new();	
    				        $tag->setproperty('tipo','celda');
    				        $tag->setproperty('name','buque_' . $x_operaciones);
    				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
    				        $tag->setproperty('content',$content_buque);
    				        my $atributos=undef;
    				        $tag->setproperty('atributos',$atributos);
    				        $listado_html.=$tag->gethtml();    
    				                
    				        $Std::Config::debugging_digikol->ShowOnDebug('Cliente : ' . $desc_cliente . '  <br>');	                
				            #==== Detalle de la Columna Cliente
				            my $tag = Std::HTMLObject->new();	
				            $tag->setproperty('tipo','celda');
				            $tag->setproperty('name','cliente_' . $i);
				            $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				            $tag->setproperty('content',$desc_cliente);
				            my $atributos=undef;
				            $tag->setproperty('atributos',$atributos);
				            $listado_html.=$tag->gethtml();

			                #==== Detalle de la Columna Total Adelantado Cliente
		                    $numero = Std::Numero->new($monto_ant);
		                    my $content	= $numero->FormatoNumero('MONEDA');

		                    my $tag = Std::HTMLObject->new();	
		                    $tag->setproperty('tipo','celda');
		                    $tag->setproperty('name','adelantado_cliente_' . $i);
		                    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		                    $tag->setproperty('content',$content);
		                    my $atributos=undef;
		                    $tag->setproperty('atributos',$atributos);
		                    $listado_html.=$tag->gethtml();
		            
		            
		                    #==== Detalle de la Columna Total Liquidado
		                    $numero = Std::Numero->new($monto_liq);
		                    my $content	= $numero->FormatoNumero('MONEDA');
    
	        	            my $tag = Std::HTMLObject->new();	
		                    $tag->setproperty('tipo','celda');
		                    $tag->setproperty('name','total_liquidado_' . $i);
		                    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		                    $tag->setproperty('content',$content);
		                    my $atributos=undef;
		                    $tag->setproperty('atributos',$atributos);
		                    $listado_html.=$tag->gethtml();
        
		                    if ( $i  eq 0 ){
		                        $content_acciones = $operacionaux->getBotonera();
		                    }        
		        	
		        	        #==== Detalle de la Columna Acciones
		        	     
        			        my $tag = Std::HTMLObject->new();	
				            $tag->setproperty('tipo','celda');
				            $tag->setproperty('name','acciones_' . $i); 
				            $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				            $tag->setproperty('content',$content_acciones);
				            my $atributos=undef;
				            $tag->setproperty('atributos',$atributos);
				            $listado_html.=$tag->gethtml();			 	
				          
                    
    	                    $listado_html .= "</tr>\n";
                    
                    }
                    # SI LOS DOS CURSORES SE AGOTARON SALGO
	                if (($x_liqxope eq $cantliqxope ) and   ( $x_antxope eq $cantantxope )) {
	                    $fin = 0;
	                }
                    $Std::Config::debugging_digikol->ShowOnDebug('fin : ' . $fin . '  <br>');	                

		        }
		        

	}		

    if ( $tipo_salida eq 'EX'){
        $listado_html .= $sep_registro;
    }else{    
	    $listado_html .= "<tr>\n";
	

        if ($cantoperaciones == 0)
	        {$listado_html = "No hay Operaciones.";}
        else
	    { 	
             $listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Adelando  de Cliente
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_adel_cli');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Ajustado
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ajustado');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            		
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    }	 
	return $listado_html;
    
    
}

###########################################
# Listado Completo de Movimientos x operacion
###########################################
sub listoOperacionesMovimientos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";	
	my $opelistaux;
	$Std::Config::debugging_digikol->ShowOnDebug('**---------------------------- LISTADO MOVIMIENTOS -------------------------** <br>');
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteMovimientoCompletoExcel($sep_campo, $sep_registro, 'FULL');
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	}    
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $total_gen_pes_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $content_pesos	= 0;
	my $content_fecha	= "";
	my $content_cotiz	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
	my $x_movs			= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	my $cliente_aux;
	if ( $forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0"){
	$Std::Config::debugging_digikol->ShowOnDebug('es distinto : ' . $forminput->getfield('cliente') . '  <br>');    
		$cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
							$id_sucursal_input, $forminput->getfield('cliente') );
		#my $query		= Std::Query->new($conexionbd->conexion());
		#$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantoperaciones . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
									$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
	            # ABRO CURSOR DE MOVIMIENTOS
                my $queryst = "";
				
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
                $queryst.=" SELECT  id_sucursal, leyenda, COD_CLIENT, desc_cliente, T_COMP, N_COMP, " . 
							$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis') . " , cotiz,  unidades, pesos ";
	            $queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
				if ( $forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0"){
					 $queryst.=" WHERE COD_CLIENT = '" .  $cliente_aux->getProperty('codigo_cliente') . "' " ;
				 }			
	            $queryst.=" ORDER BY id_sucursal, COD_CLIENT  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arreglomovxope	= $query->getfilas();		   
	            my $cantmovxope		= $query->getcantfilas();
	
                my $clienteant="";
				my $sucursal_aux;
				my $imp_dol_x_cli 	= 0;
				my $imp_pes_x_cli	= 0;
				my $imprimo_subtotal	= 0;
				my $total_dol_x_ope 	= 0; 
				my $total_pes_x_ope		= 0; 
				
				## Ciclo los movimientos
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};

				for ($x_movs=0; $x_movs<$cantmovxope; )
				{
					if ( $forminput->getfield('salida') eq 'EX'){
						$listado_html .= $sep_registro;
					}else{
						$listado_html .= "<tr>\n";
					}	
					my $desc_cliente="";
			        # ---------------------------------------------------------
					# SI CAMBIO DE CLIENTE ARMO EL ENCABEZADO
					# --------------------------------------------------------
					if ($arreglomovxope->[$x_movs]{'id_sucursal'} . "-" .  
														$arreglomovxope->[$x_movs]{'COD_CLIENT'} ne $clienteant)
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $x_movs . '<br>');
						
						# SOLO Imprimo Subtotal despues del primer Registro
						if ( $imprimo_subtotal ne 0 )
						{
								# Tengo que Imprime el Subtotal para ello creo un Registro Nuevo en la Tabla
								# Imprimo linea de totales
								$content_cliente  		= "SubTotal";
								$content_cbte			= "&nbsp";
								$content_fecha			= "&nbsp";
								$content_cotiz			= "&nbsp";
								$content_dolares		= $imp_dol_x_cli;
								$content_pesos			= $imp_pes_x_cli;
								# En la proxima ejecucion no debo imprimir el Subtotal
								$imprimo_subtotal = 0;
								$imp_dol_x_cli 	= 0;
								$imp_pes_x_cli	= 0;

								
						} else {

							$clienteant    			= $arreglomovxope->[$x_movs]{'id_sucursal'} . "-" .  
														$arreglomovxope->[$x_movs]{'COD_CLIENT'};
							$sucursal_aux			= Ope::Sucursal->new($conexionbd->conexion(), 
														$arreglomovxope->[$x_movs]{'id_sucursal'});
							$content_cliente  		= $sucursal_aux->getProperty('nombre_sucursal') . 
															"  -  "  . $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_cbte			= $arreglomovxope->[$x_movs]{'T_COMP'} . "." . 
														$arreglomovxope->[$x_movs]{'N_COMP'};
							$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
							$content_cotiz			= $arreglomovxope->[$x_movs]{'cotiz'} ;
							$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
							$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};

						}
						
					}else {
						$content_cliente  		= "&nbsp";
						$content_cbte			= $arreglomovxope->[$x_movs]{'T_COMP'} . "." . 
													$arreglomovxope->[$x_movs]{'N_COMP'};
						$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
						$content_cotiz			= $arreglomovxope->[$x_movs]{'cotiz'} ;
						$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
						$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};
						
					}
					
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                    ##}
					$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
					if ($content_cliente ne "SubTotal") {
						$imp_dol_x_cli 		 = $imp_dol_x_cli + $arreglomovxope->[$x_movs]{'unidades'};
						$imp_pes_x_cli 		 = $imp_pes_x_cli + $arreglomovxope->[$x_movs]{'pesos'};
						$total_dol_x_ope	 = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_pes_x_ope 	 = $total_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_gen_pes_x_ope = $total_gen_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$x_movs++;
						$imprimo_subtotal = 1;
					}
					
					$content_acciones 	= "&nbsp";
					$content_nro_ope	= "&nbsp";
					$content_buque 		= "&nbsp";
					
		        } ## Fin del ciclo de los comprobantes por operacion
				# Subtotal Para el Ultimo Cliente de la Operacion
				if ($cantmovxope) {
					# Imprimo linea de totales
					$content_nro_ope		= "&nbsp";
					$content_cliente  		= "SubTotal";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_cotiz			= "&nbsp";
					$content_dolares		= $imp_dol_x_cli;
					$content_pesos			= $imp_pes_x_cli;

					$listado_html .= "<tr>\n";				
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		 		        


					# Imprimo linea de totales
					$content_nro_ope		= "Total";
					$content_cliente  		= "&nbsp";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_cotiz			= "&nbsp";
					$content_dolares		= $total_dol_x_ope;
					$content_pesos			= $total_pes_x_ope;
					
				
					# Mando saldo por mail de todas las operaciones seleccionadas.
					if ( $forminput->getfield('cb_saldo') eq 'Y' )
					{
						$opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'}, 'Y');
						$opelistaux->ArmoArchivos();
					}	
					$listado_html .= "<tr>\n";				
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											, $sep_campo
											, $sep_registro); 
		 
				}
	}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   

		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','Total General');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Comprobante
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_comprobante');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Fecha
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			 #==== Pie de la Columna Fecha
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cotiz');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $numero = Std::Numero->new($total_gen_pes_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            
			#==== Pie de la Columna Pesos
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_pesos');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();			
			
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos

  ###########################################
# Listado Completo de Movimientos x Nuevo
###########################################
sub listoOperacionesMovimientosPorCliente()
{
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;

		
    my $listado_html	="";	
	my $opelistaux;
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
	
	if ( $forminput->getfield('salida') ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	}    
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $total_gen_pes_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_tcomp	= "";
	my $content_dolares = 0;
	my $content_pesos	= 0;
	my $content_fecha	= "";
	my $content_cotiz	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
	my $x_movs			= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	my $x_ope_excel	= 0; 
	my $arreglo_listado	;
	
	my $cliente_filtro ;
	my $cliente_aux;
	if ( $forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0"){
	
		$Std::Config::debugging_digikol->ShowOnDebug('es distinto : ' . $forminput->getfield('cliente') . '  <br>');    
		$cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
							$id_sucursal_input, $forminput->getfield('cliente') );
		#my $query		= Std::Query->new($conexionbd->conexion());
		#$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	#$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	#$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantoperaciones . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
									$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
	            # ABRO CURSOR DE MOVIMIENTOS
                my $queryst = "";
				
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
                $queryst.=" SELECT  leyenda, COD_CLIENT, desc_cliente, T_COMP, N_COMP, " . 
							$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis') . " , cotiz, unidades, pesos ";
	            $queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
				if ( $forminput->getfield('cliente') ne ""  and $forminput->getfield('cliente') ne "0" ){
					 $queryst.=" WHERE COD_CLIENT = '" . $cliente_aux->{'codigo_cliente'} . "' " ;
				 }			
	            $queryst.=" ORDER BY COD_CLIENT  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arreglomovxope	= $query->getfilas();		   
	            my $cantmovxope		= $query->getcantfilas();
	
                my $clienteant="";
				my $imp_dol_x_cli 	= 0;
				my $imp_pes_x_cli	= 0;
				my $imprimo_subtotal	= 0;
				my $total_dol_x_ope 	= 0; 
				my $total_pes_x_ope		= 0; 
				
				## Ciclo los movimientos
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};

				for ($x_movs=0; $x_movs<$cantmovxope; )
				{
					if ( $forminput->getfield('salida') ne 'EX')
						{$listado_html .= "<tr>\n";}	
						
					my $desc_cliente="";
					
					$content_tcomp		= $arreglomovxope->[$x_movs]{'T_COMP'};
					
					if ( ($content_tcomp eq 'REC' ) or ($content_tcomp eq 'NCI' )) {
						$content_tcomp = 'ADV';
					} elsif ($content_tcomp eq 'N/C' ) {
						$content_tcomp = 'C/N';
					} elsif 	($content_tcomp eq 'FAC' ) {
						$content_tcomp = 'INV';
					}
					
			        # ---------------------------------------------------------
					# SI CAMBIO DE CLIENTE ARMO EL ENCABEZADO
					# --------------------------------------------------------
					if ($arreglomovxope->[$x_movs]{'COD_CLIENT'} ne $clienteant)
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $x_movs . '<br>');
						
						# SOLO Imprimo Subtotal despues del primer Registro
						if ( $imprimo_subtotal ne 0 )
						{
								# Tengo que Imprime el Subtotal para ello creo un Registro Nuevo en la Tabla
								# Imprimo linea de totales
								$content_cliente  		= "SubTotal";
								$content_cbte			= "&nbsp";
								$content_fecha			= "&nbsp";
								$content_cotiz			= "&nbsp";
								$content_dolares		= $imp_dol_x_cli;
								$content_pesos			= $imp_pes_x_cli;
								# En la proxima ejecucion no debo imprimir el Subtotal
								$imprimo_subtotal = 0;
								$imp_dol_x_cli 	= 0;
								$imp_pes_x_cli	= 0;

								
						} else {

							$clienteant    			= $arreglomovxope->[$x_movs]{'COD_CLIENT'};
							$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_cbte			= $content_tcomp . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
							$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
							$content_cotiz			= $arreglomovxope->[$x_movs]{'cotiz'} ;
							$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
							$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};
						}
						
					}else {
						$content_cliente  		= "&nbsp";
						$content_cbte			= $content_tcomp . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
						$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
						$content_cotiz			= $arreglomovxope->[$x_movs]{'cotiz'} ;
						$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
						$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};
											
					}
					
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											, $sep_campo
											, $sep_registro); 
					$Std::Config::debugging_digikol->ShowOnDebug('Comprobante: ' . $content_cbte. '  <br>');			
					# Agrego Datos al Arreglo

					if ( $forminput->getfield('salida') eq 'EX') {
						$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= $content_nro_ope;
						if ( $content_buque eq "&nbsp" ) {
							$arreglo_listado->[$x_ope_excel]{'buque'} 			= "";
						} else {
							$arreglo_listado->[$x_ope_excel]{'buque'} 			= $content_buque;
						}
						$arreglo_listado->[$x_ope_excel]{'cliente'}			= $content_cliente;
						$arreglo_listado->[$x_ope_excel]{'comprobante'}		= $content_cbte;
						$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= $content_fecha;
						$arreglo_listado->[$x_ope_excel]{'cotiz'}			= $content_cotiz;
						$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo MOV: ' . $arreglo_listado->[$x_ope_excel]{'buque'}. '  <br>');
						$x_ope_excel++;
						
					}
                    ##}
					$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
					if ($content_cliente ne "SubTotal") {
						$imp_dol_x_cli = $imp_dol_x_cli + $arreglomovxope->[$x_movs]{'unidades'};
						$imp_pes_x_cli = $imp_pes_x_cli + $arreglomovxope->[$x_movs]{'pesos'};
						$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_pes_x_ope = $total_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_gen_pes_x_ope = $total_gen_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$x_movs++;
						$imprimo_subtotal = 1;
					}
					
					$content_acciones 	= "&nbsp";
					$content_nro_ope	= "&nbsp";
					$content_buque 		= "&nbsp";
					
		        } ## Fin del ciclo de los comprobantes por operacion
				# Subtotal Para el Ultimo Cliente de la Operacion
				if ($cantmovxope) {
					# Imprimo linea de totales
					$content_nro_ope		= "&nbsp";
					$content_cliente  		= "SubTotal";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_cotiz			= "&nbsp";
					$content_dolares		= $imp_dol_x_cli;
					$content_pesos			= $imp_pes_x_cli;
				
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 


					# Imprimo linea de totales
					$content_nro_ope		= "Total";
					$content_cliente  		= "&nbsp";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_cotiz			= "&nbsp";
					$content_dolares		= $total_dol_x_ope;
					$content_pesos			= $total_pes_x_ope;
					
				
					# Mando saldo por mail de todas las operaciones seleccionadas.
					if ( $forminput->getfield('cb_saldo') eq 'Y' )
					{
						$opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'}, 'Y');
						$opelistaux->ArmoArchivos();
					}	
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_cotiz
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro
											); 
		
					# Agrego Datos al Arreglo

					if ( $forminput->getfield('salida') eq 'EX') {
						$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= "";
						$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total";
						$arreglo_listado->[$x_ope_excel]{'cliente'}			= "";
						$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
						$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
						$arreglo_listado->[$x_ope_excel]{'cotiz'}			= "";
						$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo OPE: ' . $content_buque. '  <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo OPE: ' . $arreglo_listado->[$x_ope_excel]{'buque'}. '  <br>');
						$x_ope_excel++;
					}
		
		 
				}
	}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX' ) {
			$Std::Config::debugging_digikol->ShowOnDebug('Total x cliente: ' . $total_gen_dol_x_ope. '  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('indice: ' . $x_ope_excel. '  <br>');
			$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= "";
			$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total General";
			$arreglo_listado->[$x_ope_excel]{'cliente'}			= "";
			$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
			$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
			$arreglo_listado->[$x_ope_excel]{'cotiz'}			= "";
			$arreglo_listado->[$x_ope_excel]{'amount'}			= $total_gen_dol_x_ope;
			$listado_html = imprimoListadoMovimientosExcelxCliente($arreglo_listado, $x_ope_excel);
	 } else {	   
		$listado_html .= "<tr>\n";
		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Comprobante
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_comprobante');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Fecha
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			#==== Pie de la Columna Cotiz
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cotiz');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $numero = Std::Numero->new($total_gen_pes_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            
			#==== Pie de la Columna Pesos
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_pesos');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();			
			
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos x Cliente
  
 
sub imprimoListadoMovimientosExcelxCliente{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "MovimientosCliente" .  $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero archivo excel..... ' . $cantoperaciones .  '<br>');
	
	open F_LOG, "> ../../log/MovimientosCliente.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 32);
		 $worksheet->set_column(1, 1, 68);
		$worksheet->set_column(2, 4, 15);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

		# Create a format for the stock price
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
		## Inserto logo de ISA
		
		$worksheet->insert_image('C1', 'G:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
		#$worksheet->insert_image('C1', '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logoisa.jpg',30,0);
		
		my $head_line = 1;
		$worksheet->write($head_line, 0, 'DATE: '	   , $header);
		$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'CLIENT: '						   ,$header);
	    $worksheet->write($head_line, 1, $arreglo_listado->[0]{'cliente'}  ,$header);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'TOTAL AMOUNT: '		   ,$header);
		$worksheet->write($head_line, 1, $arreglo_listado->[$cantoperaciones]{'amount'}  ,$f_price_head);
		
		
		
				
		$head_line = $head_line + 4;
		
	    $worksheet->write($head_line, 0, 'VESSEL', 							$header);
	    $worksheet->write($head_line, 1, 'INVOICES/ CREDITS / ADVANCES', 	$header);
		$worksheet->write($head_line, 2, 'DATE',							$header);
		$worksheet->write($head_line, 3, 'COTIZ' , 							$header);
		$worksheet->write($head_line, 4, 'AMOUNT' , 						$header);
	    
		
		my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
			$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
			if ( $arreglo_listado->[$x_operaciones]{'buque'} eq 'Total'){
				$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'buque'},		$formato_texto);
				$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'amount'},   	$formato_price); 
			}else{	
				$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'buque'},		$f_text);
				$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'amount'},   	$f_price); 
			}	
			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'comprobante'}, 	$f_text);
			$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'fecha_emis'},  	$f_date);
			$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'cotiz'},  		$f_price);
			
		
			$rec_line += 1;
		} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		print F_LOG "============================================================================================\n"; 
		print F_LOG "Fin ImprimoMovimientosxCliente \n"; 
		print F_LOG "============================================================================================\n"; 
		close F_LOG;
		return $file_name;
 } # Fin Funcion  Movimientos
 
  ###########################################
# Listado Completo de Movimientos x operacion - RMV
###########################################
sub listoOperacionesResumenMovimientos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		= "";		
    
	## GENERO ENCABEZADO
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteMovimientoCompletoExcel($sep_campo, $sep_registro, 'RES');
	}    
	else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'RES');
	}    
	
	## GENERO DETALLE
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $content_estado	= "";
	my $content_fecha	= "";
	my $content_courier	= "";
	my $curr_rec		= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	my $cliente_aux;
	 if ( $forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0"){
		$Std::Config::debugging_digikol->ShowOnDebug('es distinto : ' . $forminput->getfield('cliente') . '  <br>');    
		$cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
							$id_sucursal_input, $forminput->getfield('cliente') );
		 #my $query		= Std::Query->new($conexionbd->conexion());
		 #$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	#$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
		{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(),
											$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
				
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
				$content_estado		= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
				
				
				
				if ( $arreglooperaciones->[$x_operaciones]{'estado'} eq 'SB' )
				{
					# Tomo la información de Tango
					# ABRO CURSOR DE MOVIMIENTOS
					my $queryst = "";
				
					$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
					$queryst.=" SELECT  leyenda, COD_CLIENT, desc_cliente, sum(unidades) dolares ";
					$queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
					if ( $forminput->getfield('cliente') ne ""  and $forminput->getfield('cliente') ne "0" ){
						$queryst.=" WHERE COD_CLIENT = '" . $cliente_aux->{'codigo_cliente'} . "' " ;
					}	
					$queryst.=" GROUP BY leyenda, COD_CLIENT, desc_cliente  "; 				
					$queryst.=" ORDER BY COD_CLIENT  "; 
		
					$Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
		            my $query		= Std::Query->new($conexionbd->conexion());
		            $query->querymultiple($queryst);
				    my $arreglomovxope	= $query->getfilas();		   
		            my $cantmovxope		= $query->getcantfilas();
		
	              	my $total_dol_x_ope 	= 0; 
							
					## Ciclo los movimientos
					if ( $cantmovxope){
						$Std::Config::debugging_digikol->ShowOnDebug('Hay mov. para  : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');
						$content_acciones 	= $operacionaux->getBotonera();
						$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
						$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$content_estado		= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
						if ( $arreglooperaciones->[$x_operaciones]{'estado'} eq 'SB')
						{
							$content_fecha		= $arreglooperaciones->[$x_operaciones]{'fmt_fecha_da_sent'};
							$content_courier	= $operacionaux->getProperty('nro_courier');
						}
						else{
							$content_fecha		= "&nbsp";
							$content_courier	= "&nbsp";
						}


						for (my $x_movs=0; $x_movs<$cantmovxope; $x_movs++ )
						{
							$Std::Config::debugging_digikol->ShowOnDebug('x_movs : ' . $x_movs . '  <br>');    
							if ( $forminput->getfield('salida') eq 'EX'){
								$listado_html .= $sep_registro;
							}else{
								$listado_html .= "<tr>\n";
							}	
							$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_dolares		= $arreglomovxope->[$x_movs]{'dolares'};
					
							$listado_html .= imprimoDetalleMovimientosResumen ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_dolares
											, $content_estado
											, $content_fecha
											, $content_courier	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                  
							$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
							$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
							$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
					
							if ( $forminput->getfield('salida') eq 'PT'
							   || $forminput->getfield('salida') eq 'MA') {
								$content_acciones 	= "&nbsp";
								$content_nro_ope	= "&nbsp";
								$content_buque 		= "&nbsp";
								$content_fecha 		= "&nbsp";
								$content_courier	= "&nbsp";
							}
						
						} ## Fin del ciclo de los movientos por cliente de una  operacion
						# Imprimo linea de totales
						if ( $forminput->getfield('salida') eq 'PT'
							   || $forminput->getfield('salida') eq 'MA') {
							$content_nro_ope		= "&nbsp";
							$content_cliente  		= "Total";
							$content_buque 			= "&nbsp";
							$content_dolares		= $total_dol_x_ope;
					
							$listado_html .= imprimoDetalleMovimientosResumen ( 
										  $cantmovxope + 1
										, $x_operaciones 
										, $content_nro_ope 
										, $content_buque
										, $content_cliente
										, $content_dolares
										, $content_estado
										, $content_fecha
										, $content_courier	
										, $content_acciones
										, $forminput->getfield('salida')
										,$sep_campo
										, $sep_registro); 
						}
					
				
					}
				}else{ # Estado distinto a SB
					if ( $forminput->getfield('salida') eq 'EX'){
							$listado_html .= $sep_registro;
					}else{
							$listado_html .= "<tr>\n";
					}	
					my $queryst = "";
					$queryst.=" SELECT  * ";
					$queryst.=" FROM isa_totales_operaciones";
					$queryst.=" WHERE 1=1 ";
					$queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
				$Std::Config::debugging_digikol->ShowOnDebug('Query tot operaciones : ' . $queryst . '  <br>');   
					my $query		= Std::Query->new($conexionbd->conexion());
					my $totales_opeaux	= $query->queryrecord($queryst);
					
					$content_fecha		= "&nbsp";
					$content_courier	= "&nbsp";
					$content_dolares    = $totales_opeaux->{'tot_adel_cli'} - $totales_opeaux->{'tot_adel_prov'} - $totales_opeaux->{'tot_proveedores'};
					$Std::Config::debugging_digikol->ShowOnDebug('Dolares: ' . $content_dolares . '  <br>');
					$total_gen_dol_x_ope = 		$total_gen_dol_x_ope + 	$content_dolares;		
					$listado_html .= imprimoDetalleMovimientosResumen ( 
										 $x_operaciones		
										, $x_operaciones 
										, $content_nro_ope 
										, $content_buque
										, "" ### No pongo cliente porque los adelantes no sé de que cliente pertenecen.
										, $content_dolares
										, $content_estado
										, $content_fecha
										, $content_courier	
										, $content_acciones
										, $forminput->getfield('salida')
										,$sep_campo
										, $sep_registro); 
					
				}
				
		}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";
		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Estado
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_estado_op');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Fecha DA
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha_da');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna nro_courier
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro_courier');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos Resumen
  
###########################################
# Listado Cliente Resumen Movimientos
###########################################
sub listoClientesResumenMovimientos(){

    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		= "";		
    
	## GENERO ENCABEZADO
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteClienteMovimientoResumenExcel($sep_campo, $sep_registro);
	}    
	else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaClientesMovimientosResumen($listado_html);
	}    
	
	## GENERO DETALLE
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $content_sucursal = "";
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $curr_rec		= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	my $cliente_aux;
	 if ( $forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0"){
		$Std::Config::debugging_digikol->ShowOnDebug('cliente : ' . $forminput->getfield('cliente') . '  <br>');    
		$Std::Config::debugging_digikol->ShowOnDebug('es id_sucursal_input : ' . $id_sucursal_input . '  <br>');    
		$cliente_aux = Ope::Cliente->new($conexionbd->conexion()
								, $id_sucursal_input
								, $forminput->getfield('cliente')
								);
		$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_aux->getProperty('codigo_cliente') . '  <br>');    
							
		 #my $query		= Std::Query->new($conexionbd->conexion());
		 #$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	
	# ABRO CURSOR DE MOVIMIENTOS
    my $queryst = "";
				
	# 'CLIENTE' resumen por cliente 
	$queryst.=" SELECT  suc.nombre_sucursal, COD_CLIENT, desc_cliente, leyenda, id_operacion , nombre_buque, sum(unidades) dolares ";
	$queryst.=" FROM ComprobantesEmitidos() ce";
	$queryst.="     , isa_sucursales suc";
	$queryst.=" WHERE 1=1 " ;
	$queryst.=" AND ce.id_sucursal = suc.id_sucursal " ;
	if ( $forminput->getfield('cliente') ne "" )
		{$queryst.=" AND suc.id_sucursal = '" . $forminput->getfield('id_sucursal') . "' " ;}	
	if ( $forminput->getfield('cliente') ne ""  and $forminput->getfield('cliente') ne "0")
		{$queryst.=" AND COD_CLIENT = '" . $cliente_aux->getProperty('codigo_cliente') . "' " ;}	
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND id_operacion = " . $forminput->getfield('id_operacion');}
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND leyenda = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND id_buque = " . $forminput->getfield('buque');}
	$queryst.=" GROUP BY suc.nombre_sucursal,COD_CLIENT, desc_cliente, leyenda, id_operacion, nombre_buque  "; 				
	$queryst.=" ORDER BY suc.nombre_sucursal,COD_CLIENT, leyenda  "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Cli Mov : ' . $queryst . '  <br>');                             
    my $query		= Std::Query->new($conexionbd->conexion());
    $query->querymultiple($queryst);
    my $arreglomovxope	= $query->getfilas();		   
    my $cantmovxope		= $query->getcantfilas();
	
    my $total_dol_x_ope 	= 0; 

	for (my $x_movs=0; $x_movs<$cantmovxope; $x_movs++ )
	{
		
		if ( $forminput->getfield('salida') eq 'EX'){
			$listado_html .= $sep_registro;
		}else{
			$listado_html .= "<tr>\n";
		}	
								
		$content_sucursal		= $arreglomovxope->[$x_movs]{'nombre_sucursal'};
		$content_nro_ope		= $arreglomovxope->[$x_movs]{'leyenda'};
		$content_buque 		= $arreglomovxope->[$x_movs]{'nombre_buque'};
		$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
		$content_dolares		= $arreglomovxope->[$x_movs]{'dolares'};
		
		$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $arreglomovxope->[$x_movs]{'id_operacion'}. '<br>');    
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglomovxope->[$x_movs]{'id_operacion'});
		$content_acciones 	= $operacionaux->getBotonera();
							
		$listado_html .=imprimoDetalleMovimientosClienteResumen ( 
											  $x_movs 
											, $content_sucursal 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_dolares	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                  
		$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
		$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
		$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
					
				
	} ## Fin del ciclo de los movientos por cliente de una  operacion
				# Imprimo linea de totales
				# $content_nro_ope		= "Total";
				# $content_cliente  		= "&nbsp";
				# $content_buque 			= "&nbsp";
				# $content_dolares		= $total_dol_x_ope;
			
					
				# $listado_html .= imprimoDetalleMovimientosClienteResumen ( 
										  # $cantmovxope + 1
										# , $content_nro_ope 
										# , $content_buque
										# , $content_cliente
										# , $content_dolares	
										# , $content_acciones
										# , $forminput->getfield('salida')
										# ,$sep_campo
										# , $sep_registro); 
		 
				
		
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";
		
		if ($cantmovxope == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Sucursal
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_sucursal');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
  } # Fin Funcion  Cliente Movimientos Resumen
  
sub imprimoDetalleMovimientos () {
		my $x_movs = shift; 
		my $x_operaciones = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_cbte	= shift;  #$arreglomovxope->[$x_movs]{'T_COMP'} . " - " . $arreglomovxope->[$x_movs]{'N_COMP'}
		my $content_fecha	= shift;  # $content_fecha $arreglomovxope->[$x_movs]{'fecha_emis'} 
		my $content_cotiz	= shift;
		my $content_dolares	= shift; 
		my $content_pesos	= shift;
		my $content_acciones = shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda	= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltado = $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_nro_ope eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT'
			|| $tipo_salida eq 'MA' ) {
					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					if ( $content_cliente eq "SubTotal" ){
							$tag->setproperty('clasecss',$estiloCelda);
					}else{		
							$tag->setproperty('clasecss',$estiloCeldaResaltado);
					}		
				    $tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

                    #==== Detalle de la Columna Comprobante
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','comprobante_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_cbte);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Fecha
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','fecha_emis_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_fecha );
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Cotizacion
					$Std::Config::debugging_digikol->ShowOnDebug('COTIZACION  xxx' . $content_cotiz . 'xxxx<br>');
					my $content	= "&nbsp";
					if ($content_cotiz > 0.00)
		            {
						$numero = Std::Numero->new($content_cotiz);
						$content = $numero->FormatoNumero('MONEDA');
					}	
					$Std::Config::debugging_digikol->ShowOnDebug('COTIZACION  CONTENT xxx' . $content . 'xxxx<br>');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','cotiz_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
	
			        #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            
		            
		            #==== Detalle de la Columna Monto en Pesos
		            $numero = Std::Numero->new($content_pesos);
		            my $content	= $numero->FormatoNumero('MONEDA');
    
	        	    my $tag = Std::HTMLObject->new();	
		            $tag->setproperty('tipo','celda');
		            $tag->setproperty('name','pesos_' . $x_movs );
		            $tag->setproperty('clasecss',$estiloCeldaNumero);
		            $tag->setproperty('content',$content);
		            my $atributos=undef;
		            $tag->setproperty('atributos',$atributos);
		            $listado_html.=$tag->gethtml();
        
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_cbte eq "&nbsp" ) {
						$content_cbte = " ";
				}			
				if ( $content_fecha eq "&nbsp" ) {
						$content_fecha = " ";
				}
				if ( $content_cotiz eq "&nbsp" ) {
						$content_cotiz = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				if ( $content_pesos eq "&nbsp" ) {
						$content_pesos = " ";
				}	
				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$listado_html	.= $content_cbte          . $sep_campo;
				$listado_html	.= $content_fecha         . $sep_campo;
				$listado_html	.= $content_cotiz         . $sep_campo;
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
				$numero = Std::Numero->new($content_pesos);
		        my $contentp = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentp 		  . $sep_campo;
			}			
        return $listado_html; 
		
}

sub imprimoDetalleMovimientosResumen () {
		my $x_movs = shift; 
		my $x_operaciones = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_dolares	= shift; 
		my $content_estado	= shift;
		my $content_fecha	= shift;
		my $content_courier	= shift;
		my $content_acciones 	= shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda				= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltadoSimple 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_cliente eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT'
			|| $tipo_salida eq 'MA'  ) {
					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltadoSimple);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					$tag->setproperty('clasecss',$estiloCelda);
					$tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

        	        #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            

			    #==== Detalle de la Columna Estado
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','estado_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_estado);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

		
			    #==== Detalle de la Columna fecha_da
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','fecha_da_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_fecha);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

			    #==== Detalle de la Columna courier
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','courier_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_courier);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

			            
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				#$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				if ( $content_fecha eq "&nbsp" ) {
						$content_fecha = " ";
				}
				if ( $content_courier eq "&nbsp" ) {
						$content_courier = " ";
				}

				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
				$listado_html	.= $content_estado       . $sep_campo;
				$listado_html	.= $content_fecha       . $sep_campo;
				$listado_html	.= $content_courier       . $sep_campo;
			}			
        return $listado_html; 
		
}

sub imprimoDetalleMovimientosClienteResumen () {
		my $x_movs = shift; 
		my $content_sucursal = shift ;
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_dolares	= shift; 
		my $content_acciones = shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda				= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_nro_ope eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT'
			|| $tipo_salida eq 'MA'  ) {
		
					#==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','sucursal_' . $x_movs);
					$tag->setproperty('clasecss',$estiloCelda);
					$tag->setproperty('content',$content_sucursal);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					$tag->setproperty('clasecss',$estiloCelda);
					$tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_movs);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_movs);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            
		            
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				if ( $content_sucursal eq "&nbsp" ) {
						$content_sucursal = " ";
				}
				#$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				$listado_html	.= $content_sucursal       . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
			}			
        return $listado_html; 
		
}
sub armoDetalleLiquidaciones(){
    
    my $sep_campo           = shift;
	my $sep_registro        = shift;
	my $iteracion           = shift;
	my $nro_ext_operacion   = shift;
    my $nombre_buque        = shift;
    my $nombre_cliente      = shift;
    my $monto_ant           = shift;
    my $monto_liq           = shift;
    
    my $txt_detalle = "";

    my $numero = Std::Numero->new($monto_ant);
    my $t_monto_ant = $numero->FormatoNumero('decimal');    

    $numero = Std::Numero->new($monto_liq);
    my $t_monto_liq = $numero->FormatoNumero('decimal');    

    $txt_detalle   .= $sep_registro;
    if ( $iteracion ne 0 ){
        $txt_detalle	.= " "     . $sep_campo;
        $txt_detalle	.= " "     . $sep_campo;
    }else{    
   	    $txt_detalle	.= $nro_ext_operacion     . $sep_campo;
   	    $txt_detalle	.= $nombre_buque          . $sep_campo;
   	}    
   	
   	$txt_detalle	.= $nombre_cliente        . $sep_campo;
   	$txt_detalle	.= $t_monto_ant             . $sep_campo;
   	$txt_detalle	.= $t_monto_liq             . $sep_campo;
    	
    return $txt_detalle;
    
}    	
sub armoEncabezadoTablaLiquidado() {
    
    my $listado_html   = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cobrado de Clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_recibos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adelantado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Liquidado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Liquidado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
 } 

sub listoOperacionesFinanciero1 {


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	
    
	my $listado_html		="";	
    my $ncs_provee_tot    	= 0;	
    my $facts_provee_tot    = 0;
    my $facts_vta_facts_tot = 0;
	my $ncs_vta_tot			= 0;

	if ( $salida ne 'EX')
	{
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Nro. Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
			
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Principal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_principal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Principal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Item');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_modulo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Módulo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	}	
	
	
	my $numero              = "";
	my $saldo               = 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	
	my $ind_ope	= 0;
	
	my $operacionaux = Ope::Operacion->new( $conexionbd->conexion(), $arreglooperaciones->[0]{'id_operacion'} );
	my $queryst = "";
	$queryst.=" SELECT  nombre_sucursal, T_COMP, N_COMP, desc_proveedor, COD_PROVEE, descripcion, total_factura";
	$queryst.=" FROM ComprobantesFACsProveexOpe(" . $arreglooperaciones->[0]{'id_operacion'} . ") ";
	$queryst.=" ORDER BY descripcion " ;
    
	$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE FACTS PROVEEDORES ' . $queryst .  '<br>');
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arregloproveedores	= $queryoperaciones->getfilas();		   
	my $cantoproveedores	= $queryoperaciones->getcantfilas();  
	$facts_provee_tot    = 0;		
		
	### Ciclo de facturas de proveedor para la operación.
	for (my $x_ops=0; $x_ops<$cantoproveedores; $x_ops++)
	{
		$facts_provee_tot = $facts_provee_tot + $arregloproveedores->[$x_ops]{'total_factura'} * -1; 
			
		if ( $salida eq 'EX')
		{
			$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
			$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $arregloproveedores->[$x_ops]{'nombre_sucursal'};
			$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[0]{'nombre_buque'};
			$arreglo_listado->[$ind_ope]{'principal'}			= $arregloproveedores->[$x_ops]{'desc_proveedor'};
			$arreglo_listado->[$ind_ope]{'item'}				= $arregloproveedores->[$x_ops]{'descripcion'};
			$arreglo_listado->[$ind_ope]{'modulo'}				= 'CP';
			$arreglo_listado->[$ind_ope]{'comprobante'}			= $arregloproveedores->[$x_ops]{'T_COMP'} . "." . 
																		$arregloproveedores->[$x_ops]{'N_COMP'};
			$arreglo_listado->[$ind_ope]{'importe'}				=  $arregloproveedores->[$x_ops]{'total_factura'} * -1; 
			$arreglo_listado->[$ind_ope]{'linea_total'}			= 'false';	
						
			$ind_ope++;
		}else{		
			$listado_html .= "<tr>\n";
						
			#==== Detalle de la Columna Nro de Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nrocpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','succpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$arregloproveedores->[$x_ops]{'nombre_sucursal'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buquecpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[0]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Principal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','principalcpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arregloproveedores->[$x_ops]{'desc_proveedor'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Item
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','itemcpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arregloproveedores->[$x_ops]{'descripcion'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Modulo
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','modulocpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content','CP');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Comprobante
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobantecpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$arregloproveedores->[$x_ops]{'T_COMP'} . "." . 
													$arregloproveedores->[$x_ops]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Importe
			my $content="";
			my $numero = Std::Numero->new($arregloproveedores->[$x_ops]{'total_factura'} * -1);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobantecpfact_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content);
			 my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";		
		}
	} ## Fin for de comprobantes  facts por operación x operación.
			
	### Imprimo línea totales facs
	if ( $salida eq 'EX')
	{
		$arreglo_listado->[$ind_ope]{'linea_total'}	= 'subtotal';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= '';
		$arreglo_listado->[$ind_ope]{'principal'}			= '';
		$arreglo_listado->[$ind_ope]{'item'}				= '';
		$arreglo_listado->[$ind_ope]{'modulo'}				= '';
		$arreglo_listado->[$ind_ope]{'comprobante'}			= '';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $facts_provee_tot; 
						
		$ind_ope++;
	}else{		
		$listado_html .= "<tr>\n";
						
		#==== Detalle de la Columna Nro de Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nrocpfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','succpfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
			
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buquecpfact');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		#==== Detalle de la Columna Principal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','principalcpfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemcpfact'  );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','modulocpfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comprobantecpfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($facts_provee_tot);
		$content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_facts_proveecpfact');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";		
	}  ## Termino linea sumatoria de facts de provee
						
	## Ahora traigo las NCs
		
	my $queryst = "";
	$queryst.=" SELECT  id_sucursal, T_COMP, N_COMP, NOM_PROVEE, importe, imp_percep, MON_CTE, COTIZACION ";
	$queryst.=" FROM ComprobantesNCSxOpeVinculadas('" . $operacionaux->getProperty('nro_ext_operacion') . "') ";
	$queryst.=" WHERE T_COMP = 'N/C' ";
	$queryst.=" ORDER BY id_sucursal, T_COMP, N_COMP, COD_PROVEE , FECHA_EMIS DESC " ;
    
    $Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE NCS PROVEEDORES ' . $queryst .  '<br>');
	
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arregloproveedoresncs	= $queryoperaciones->getfilas();		   
	my $cantoproveedoresncs	= $queryoperaciones->getcantfilas();  
	$ncs_provee_tot    		= 0;	
	my $v_impuestos 		= 0.00;	
	my $sucursalaux;
	my $compant 			= 'xx';
	my $flag				= 0;
	my $content_tcomp		= "";
	my $content_nom_provee	= "";
	my $content_importe		= "";
	my $content_sucursal	= "";
	
		
	### Ciclo de ncs de proveedores
	for (my $x_ops=0; $x_ops<$cantoproveedoresncs; $x_ops++)
	{
	
	
		$Std::Config::debugging_digikol->ShowOnDebug(' N_COMP --> ' 	.  $arregloproveedoresncs->[$x_ops]{'N_COMP'} .  '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' Imp Percep --> ' .  $arregloproveedoresncs->[$x_ops]{'imp_percep'} .  '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' COTIZACION --> ' .  $arregloproveedoresncs->[$x_ops]{'COTIZACION'} .  '<br>');
		if ( $compant ne $arregloproveedoresncs->[$x_ops]{'N_COMP'})
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug(' COMPANT ' . $compant .  '<br>');
			## Son distintos
			## Me fijo si es el primer registro
			
			if ( !$flag)
			{
				$flag = 1;
				## iguales Mismo documento
				if (  $arregloproveedoresncs->[$x_ops]{'MON_CTE'} eq 1 )
				{
					### el comprobante está en pesos
					$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'} / $arregloproveedoresncs->[$x_ops]{'COTIZACION'};
				} else {
					$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'};
				}
			} else
			{
				$Std::Config::debugging_digikol->ShowOnDebug(' Impuestos comp distintos  ' . $v_impuestos .  '<br>');
				$ncs_provee_tot = $ncs_provee_tot + ($content_importe - $v_impuestos); 
				$sucursalaux= Ope::Sucursal->new($conexionbd->conexion(), $content_sucursal);
				
				if ( $salida eq 'EX')
				{
							
					$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
					$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
					$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[0]{'nombre_buque'};
					$arreglo_listado->[$ind_ope]{'principal'}			= $content_nom_provee;
					$arreglo_listado->[$ind_ope]{'item'}					= '';
					$arreglo_listado->[$ind_ope]{'modulo'}					= 'CP';
					$arreglo_listado->[$ind_ope]{'comprobante'}			= $content_tcomp. "." . $compant;
					$arreglo_listado->[$ind_ope]{'importe'}				=  $content_importe - $v_impuestos; 
					$arreglo_listado->[$ind_ope]{'linea_total'}			= 'false';	
								
					$ind_ope++;
				}else{		
					$listado_html .= "<tr>\n";
								
					#==== Detalle de la Columna Nro de Operacion
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','nrocpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
								
					#==== Detalle de la Columna Sucursal
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','succpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$sucursalaux->getProperty('nombre_sucursal'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
								
					#==== Detalle de la Columna Buque
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','buquecpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[0]{'nombre_buque'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Principal
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','principalcpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $content_nom_provee);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Item
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','itemcpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content','');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
						
					#==== Detalle de la Columna Modulo
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','modulocpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content','CP');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Comprobante
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobantecpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content_tcomp . "." . 
												$compant);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Importe
					my $content="";
					my $numero = Std::Numero->new($content_importe  - $v_impuestos);
					$content=$numero->FormatoNumero('MONEDA');
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobantecpnc_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					$listado_html .= "</tr>\n";	
					
					
				}
				$v_impuestos = 0.00;
				if (  $arregloproveedoresncs->[$x_ops]{'MON_CTE'} eq 1 )
				{
					### el comprobante está en pesos
					$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'} / $arregloproveedoresncs->[$x_ops]{'COTIZACION'};
				} else {
					$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'};
				}	
				
			
			}
			
			$compant 			= $arregloproveedoresncs->[$x_ops]{'N_COMP'};
			$content_tcomp 		= $arregloproveedoresncs->[$x_ops]{'T_COMP'};
			$content_importe	= $arregloproveedoresncs->[$x_ops]{'importe'};
			$content_nom_provee = $arregloproveedoresncs->[$x_ops]{'NOM_PROVEE'};
			$content_sucursal = $arregloproveedoresncs->[$x_ops]{'id_sucursal'};
			$Std::Config::debugging_digikol->ShowOnDebug(' Impuestos --> ' . $v_impuestos .  '<br>');
		
		} else
		{
			## iguales Mismo documento
			if (  $arregloproveedoresncs->[$x_ops]{'MON_CTE'} eq 1 )
			{
					### el comprobante está en pesos
				$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'} / $arregloproveedoresncs->[$x_ops]{'COTIZACION'};
			} else {
				$v_impuestos = $v_impuestos + $arregloproveedoresncs->[$x_ops]{'imp_percep'};
			}	
		
			
		}
		
		
		
	} # Fin for de NCS 
	if ( $cantoproveedoresncs)
	{
		$Std::Config::debugging_digikol->ShowOnDebug(' Impuestos comp distintos  ' . $v_impuestos .  '<br>');
		$ncs_provee_tot = $ncs_provee_tot + ($content_importe - $v_impuestos); 
		$sucursalaux= Ope::Sucursal->new($conexionbd->conexion(),$content_sucursal);
				
		if ( $salida eq 'EX')
		{
						
			$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
			$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
			$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[0]{'nombre_buque'};
			$arreglo_listado->[$ind_ope]{'principal'}			= $content_nom_provee;
			$arreglo_listado->[$ind_ope]{'item'}					= '';
			$arreglo_listado->[$ind_ope]{'modulo'}					= 'CP';
			$arreglo_listado->[$ind_ope]{'comprobante'}			= $content_tcomp. "." . $compant;
			$arreglo_listado->[$ind_ope]{'importe'}				=  $content_importe - $v_impuestos; 
			$arreglo_listado->[$ind_ope]{'linea_total'}			= 'false';	
								
			$ind_ope++;
		}else{		
			$listado_html .= "<tr>\n";
							
			#==== Detalle de la Columna Nro de Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nrocpnc_' . $cantoproveedoresncs);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
								
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','succpnc_' . $cantoproveedoresncs);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$sucursalaux->getProperty('nombre_sucursal'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
								
			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buquecpnc_' . $cantoproveedoresncs);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[0]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Principal
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','principalcpnc_' . $cantoproveedoresncs);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $content_nom_provee);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Item
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','itemcpnc_' . $cantoproveedoresncs);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content','');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
						
					#==== Detalle de la Columna Modulo
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','modulocpnc_' . $cantoproveedoresncs);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content','CP');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Comprobante
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobantecpnc_' . $cantoproveedoresncs);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content_tcomp . "." . 
												$compant);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Importe
					my $content="";
					my $numero = Std::Numero->new($content_importe  - $v_impuestos);
					$content=$numero->FormatoNumero('MONEDA');
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobantecpnc_' . $cantoproveedoresncs);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					$listado_html .= "</tr>\n";	
					
					
				}
	
	
	}
		
	### Imprimo línea totales ncs
	if ( $salida eq 'EX')
	{
			
		$arreglo_listado->[$ind_ope]{'linea_total'}	= 'subtotal';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= '';
		$arreglo_listado->[$ind_ope]{'principal'}			= '';
		$arreglo_listado->[$ind_ope]{'item'}				= '';
		$arreglo_listado->[$ind_ope]{'modulo'}				= '';
		$arreglo_listado->[$ind_ope]{'comprobante'}			= '';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $ncs_provee_tot; 
						
		$ind_ope++;
	}else{		
		$listado_html .= "<tr>\n";
					
		#==== Detalle de la Columna Nro de Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nrocpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','succpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
			
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buquecpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Principal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','principalcpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemcpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== Detalle de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','modulocpnc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comprobantecpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($ncs_provee_tot);
		$content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_ncs_proveecpnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";		
	}  ## Termino linea sumatoria de ncs de provee
		
	### Ahora traigo todas las facturas de venta asociadas a este buque.
	my $queryst = "";
	$queryst.=" SELECT  * ";
	$queryst.="  FROM ComprobantesEmitidosxOpe('" . $operacionaux->getProperty('nro_ext_operacion') . "') ";
	$queryst.="  WHERE t_comp = 'FAC'";
		
	$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE FACTs DE VENTA ' . $queryst .  '<br>');
	
	
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arregloventasfacs	= $queryoperaciones->getfilas();		   
	my $cantventasfacs		= $queryoperaciones->getcantfilas();  
	$facts_vta_facts_tot    = 0;		
		
	## Ciclo facts de venta
	for (my $x_ops=0; $x_ops<$cantventasfacs; $x_ops++)
	{
	
		$sucursalaux= Ope::Sucursal->new($conexionbd->conexion(), 
										$arregloventasfacs->[$x_ops]{'id_sucursal'});
										
		### Por cada factura de venta traigo todos sus items
		my $functionComprobDet = "ComprobantesEmitidosDetallexOpeAR";
		if ( $sucursalaux->getProperty('id_sucursal') eq '1')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeAR';
		} elsif ( $sucursalaux->getProperty('id_sucursal') eq '2')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeUK';
		} elsif ( $sucursalaux->getProperty('id_sucursal') eq '3')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeUY';
		} 
		$queryst =" SELECT  * ";
		$queryst.="  FROM " . $functionComprobDet . "('" . 
							$operacionaux->getProperty('nro_ext_operacion') . "', '" . 
							$arregloventasfacs->[$x_ops]{'T_COMP'} . "', '" . 
							$arregloventasfacs->[$x_ops]{'N_COMP'} . "') ";
		
		
		$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE FACTs DE VENTA DETALLE ' . $queryst .  '<br>');
		
		my $querydetalles	= Std::Query->new($conexionbd->conexion());
		$querydetalles->querymultiple($queryst);
		my $arreglovtafacsDET	= $querydetalles->getfilas();		   
		my $cantvtafacsDET		= $querydetalles->getcantfilas();  
			
		for (my $x_fdet=0; $x_fdet<$cantvtafacsDET; $x_fdet++)
		{	
		
			$facts_vta_facts_tot = $facts_vta_facts_tot + $arreglovtafacsDET->[$x_fdet]{'IMP_NETO_P'} ; 
		
			
			if ( $salida eq 'EX')
			{
					 	
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
				$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
				$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[0]{'nombre_buque'};
				$arreglo_listado->[$ind_ope]{'principal'}			= $arregloventasfacs->[$x_ops]{'desc_cliente'};	
				$arreglo_listado->[$ind_ope]{'item'}				= $arreglovtafacsDET->[$x_fdet]{'descripcio'} . $arreglovtafacsDET->[$x_fdet]{'DESC_ADIC'};
				$arreglo_listado->[$ind_ope]{'modulo'}				= 'VT';	
				$arreglo_listado->[$ind_ope]{'comprobante'}			= $arregloventasfacs->[$x_ops]{'T_COMP'} . "." . 
																				$arregloventasfacs->[$x_ops]{'N_COMP'};
				$arreglo_listado->[$ind_ope]{'importe'}				=  $arreglovtafacsDET->[$x_fdet]{'IMP_NETO_P'}; 
				$arreglo_listado->[$ind_ope]{'linea_total'}			= 'false';	
						
				$ind_ope++;
			}else{		
				$listado_html .= "<tr>\n";
						
				#==== Detalle de la Columna Nro de Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nrovtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','sucvtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$sucursalaux->getProperty('nombre_sucursal'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buquevtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglooperaciones->[0]{'nombre_buque'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Principal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','principalvtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arregloventasfacs->[$x_ops]{'desc_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Item
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','itemvtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglovtafacsDET->[$x_fdet]{'descripcio'} . $arreglovtafacsDET->[$x_fdet]{'DESC_ADIC'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
			#==== Detalle de la Columna Modulo
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','modulovtfact_' . $x_fdet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content','VT');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Comprobante
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobantevtfact_' . $x_fdet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$arregloventasfacs->[$x_ops]{'T_COMP'} . "." . 
										$arregloventasfacs->[$x_ops]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Importe
				my $content="";
				my $numero = Std::Numero->new($arreglovtafacsDET->[$x_fdet]{'IMP_NETO_P'});
				$content=$numero->FormatoNumero('MONEDA');
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','comprobantevtfact_' . $x_fdet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				$listado_html .= "</tr>\n";		
			}
		} ## Fin for de Detalla de factura de venta
	} # Fin for de FACTS de Venta
		
	### Imprimo línea totales facts venta
	if ( $salida eq 'EX')
	{
			
		$arreglo_listado->[$ind_ope]{'linea_total'}	= 'subtotal';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= '';
		$arreglo_listado->[$ind_ope]{'principal'}			= '';
		$arreglo_listado->[$ind_ope]{'item'}				= '';
		$arreglo_listado->[$ind_ope]{'modulo'}				= '';
		$arreglo_listado->[$ind_ope]{'comprobante'}			= '';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $facts_vta_facts_tot; 
					
		$ind_ope++;
	}else{		
		$listado_html .= "<tr>\n";
					
		#==== Detalle de la Columna Nro de Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nrovtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucvtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
			
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buquevtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Principal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','principalvtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemvtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== Detalle de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','modulovtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comprobantevtfact');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($facts_vta_facts_tot);
		$content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_facts_vtavtfact' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";		
	}  ## Termino linea sumatoria de facts de venta
		
	### Ahora traigo todas las facturas de venta asociadas a este buque.
	my $queryst = "";
	$queryst.=" SELECT  * ";
	$queryst.="  FROM ComprobantesEmitidosxOpe('" . $operacionaux->getProperty('nro_ext_operacion') . "') ";
	$queryst.="  WHERE t_comp = 'N/C'";
	
    $Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE NCs DE VENTA ' . $queryst .  '<br>');
		
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arregloventasncs	= $queryoperaciones->getfilas();		   
	my $cantventasncs		= $queryoperaciones->getcantfilas();  
	$ncs_vta_tot    = 0;		
	
	## Ciclo de ncs de venta
	for (my $x_ops=0; $x_ops<$cantventasncs; $x_ops++)
	{
		$sucursalaux= Ope::Sucursal->new($conexionbd->conexion(), 
										$arregloventasncs->[$x_ops]{'id_sucursal'});
										
		### Por cada factura de venta traigo todos sus items
		my $functionComprobDet = "ComprobantesEmitidosDetallexOpeAR";
		if ( $sucursalaux->getProperty('id_sucursal') eq '1')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeAR';
		} elsif ( $sucursalaux->getProperty('id_sucursal') eq '2')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeUK';
		} elsif ( $sucursalaux->getProperty('id_sucursal') eq '3')
		{
			$functionComprobDet = 'ComprobantesEmitidosDetallexOpeUY';
		} 	
		$queryst =" SELECT  * ";
		$queryst.="  FROM " . $functionComprobDet . "('" . 
							$operacionaux->getProperty('nro_ext_operacion') . "', '" . 
							$arregloventasncs->[$x_ops]{'T_COMP'} . "', '" . 
							$arregloventasncs->[$x_ops]{'N_COMP'} . "') ";
		
		
		$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE NCs DE VENTA DETALLE ' . $queryst .  '<br>');
		
		my $querydetalles	= Std::Query->new($conexionbd->conexion());
		$querydetalles->querymultiple($queryst);
		my $arreglovtaNCsDET	= $querydetalles->getfilas();		   
		my $cantvtafacsDET		= $querydetalles->getcantfilas();  
			
		for (my $x_ndet=0; $x_ndet<$cantvtafacsDET; $x_ndet++)
		{	
			$ncs_vta_tot = $ncs_vta_tot	+ $arreglovtaNCsDET->[$x_ndet]{'IMP_NETO_P'}  ; 
		
			
			if ( $salida eq 'EX')
			{
					 	
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
				$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
				$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[0]{'nombre_buque'};
				$arreglo_listado->[$ind_ope]{'principal'}			= $arregloventasncs->[$x_ops]{'desc_cliente'};
				$arreglo_listado->[$ind_ope]{'item'}					= $arreglovtaNCsDET->[$x_ndet]{'descripcio'} ;
				$arreglo_listado->[$ind_ope]{'modulo'}					= 'VT';
				$arreglo_listado->[$ind_ope]{'comprobante'}			= $arregloventasncs->[$x_ops]{'T_COMP'} . "." . 
																			$arregloventasncs->[$x_ops]{'N_COMP'};
				$arreglo_listado->[$ind_ope]{'importe'}				=  $arreglovtaNCsDET->[$x_ndet]{'IMP_NETO_P'} * (-1); 
				$arreglo_listado->[$ind_ope]{'linea_total'}			= 'false';	
					
				$ind_ope++;
			}else{		
				$listado_html .= "<tr>\n";
						
				#==== Detalle de la Columna Nro de Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nrovtnc_' . $x_ndet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
					
				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','sucvtnc_' . $x_ndet);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$sucursalaux->getProperty('nombre_sucursal'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buquevtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[0]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Principal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','principalvtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arregloventasncs->[$x_ops]{'desc_cliente'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				#==== Detalle de la Columna Item
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','itemvtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglovtaNCsDET->[$x_ndet]{'descripcio'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna modulo
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','modulovtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content','VT');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				#==== Detalle de la Columna Comprobante
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobantevtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$arregloventasncs->[$x_ops]{'T_COMP'} . "." . 
										$arregloventasncs->[$x_ops]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Importe
			my $content="";
			my $numero = Std::Numero->new($arreglovtaNCsDET->[$x_ndet]{'IMP_NETO_P'}  * -1);
			$content=$numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobantevtnc_' . $x_ndet);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";	
		} # else html\n		
	   } ## Fin for detalle de NCS de venta
	} # Fin for de NCS de Venta
		
	### Imprimo línea totales ncs venta
	if ( $salida eq 'EX')
	{
			
		$arreglo_listado->[$ind_ope]{'linea_total'}	= 'subtotal';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= '';
		$arreglo_listado->[$ind_ope]{'principal'}			= '';
		$arreglo_listado->[$ind_ope]{'item'}				= '';
		$arreglo_listado->[$ind_ope]{'modulo'}				= '';
		$arreglo_listado->[$ind_ope]{'comprobante'}			= '';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $ncs_vta_tot * -1 ; 
					
		$ind_ope++;
	}else{		
		$listado_html .= "<tr>\n";
					
		#==== Detalle de la Columna Nro de Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nrovtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucvtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buquevtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Principal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','principalvtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemvtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','modulovtnc' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			#==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comprobantevtnc' );
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($ncs_vta_tot * -1);
		$content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_ncs_vtavtnc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";		
	}  ## Termino linea sumatoria de ncs de venta
	
	
	if ( $salida eq 'EX' ) {
		
		$arreglo_listado->[$ind_ope]{'linea_total'}	= 'total';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= '';
		$arreglo_listado->[$ind_ope]{'principal'}			= 'PROFIT OPERACION';
		$arreglo_listado->[$ind_ope]{'item'}				= '';
		$arreglo_listado->[$ind_ope]{'modulo'}				= '';
		$arreglo_listado->[$ind_ope]{'comprobante'}			= '';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $facts_provee_tot + $ncs_provee_tot + 
																$facts_vta_facts_tot - $ncs_vta_tot; 
					
		$listado_html = imprimoListadoFinanciero1($arreglo_listado, $ind_ope);
	}else{	
        
		$listado_html .= "<tr>\n";

		#==== Pie de la Columna Operacion
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna Buque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna Principal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_principal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Modulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_modulo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			#==== Pie de la Columna comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','PROFIT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $content="";
		my $numero = Std::Numero->new($facts_provee_tot + $ncs_provee_tot + $facts_vta_facts_tot - $ncs_vta_tot);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Pie de la Columna comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";
	 	
		$listado_html .= "</table>\n";		
	}
			
	return $listado_html;
    
} 
	
sub imprimoListadoFinanciero1{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "ProfitxOperacion_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarProfitxOperacion.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 12);
	$worksheet->set_column(1, 1, 25);
	$worksheet->set_column(2, 2, 15);
	$worksheet->set_column(3, 3, 75);
	$worksheet->set_column(4, 4, 70);
	$worksheet->set_column(5, 5, 10);
	$worksheet->set_column(6, 6, 25);
	$worksheet->set_column(7, 7, 20);

	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');

    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(12);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

	# Create a format for the stock price
    my $formato_texto = $workbook->add_format();
	$formato_texto->set_bold();
    $formato_texto->set_size(12);
    $formato_texto->set_align('left');
	$formato_texto->set_border(1);
	$formato_texto->set_border_color('black');

    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(12);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	##$f_price->set_num_format('0.00');
	$f_price->set_num_format('#,##0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

	# Create a format for the stock price
	my $f_price_bold = $workbook->add_format();
	$f_price_bold->set_bold();
	$f_price_bold->set_size(12);
	$f_price_bold->set_align('right');
	##$f_price->set_num_format('0.00');
	$f_price_bold->set_num_format('#,##0.00');
	$f_price_bold->set_border(1);
	$f_price_bold->set_border_color('black');
		
	# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(12);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
		
	## Inserto logo de ISA
	## $worksheet->insert_image('A1', 'E:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
	my $operacion_ant = -1;
	my $head_line = 1;
		
	
	my $v_estado = "";
	my $fmto = "";
	my $fmto_ppal = "";
	for (my $x_operaciones=0; $x_operaciones <= $cantoperaciones; $x_operaciones++)
	{
		if ( $operacion_ant ne $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} ){
			if ( $operacion_ant ne -1){
				$head_line = $head_line + 2;
			}	
			$worksheet->write($head_line, 0, 'Operación ',	$header);
			$worksheet->write($head_line, 1, 'Buque',		$header);
			$worksheet->write($head_line, 2, 'Sucursal',	$header);
			$worksheet->write($head_line, 3, 'Principal',	$header);
			$worksheet->write($head_line, 4, 'Item' , 		$header);
			$worksheet->write($head_line, 5, 'Módulo',		$header);
			$worksheet->write($head_line, 6, 'Comprobante',	$header);
			$worksheet->write($head_line, 7, 'Importe USD',	$header);


			$head_line = $head_line + 1;








			$operacion_ant = $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'};









		}
		




		if ( $arreglo_listado->[$x_operaciones]{'linea_total'} eq 'false'  or 
				$arreglo_listado->[$x_operaciones]{'linea_total'} eq 'total' )
		{
			$worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}, $fmto_ppal);
			$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	$fmto_ppal);
			$worksheet->write($head_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'}, $fmto_ppal);
			$worksheet->write($head_line, 3, $arreglo_listado->[$x_operaciones]{'principal'}, 	  	$fmto_ppal);
			$worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'item'}, 	 	 	$f_text);
			$worksheet->write($head_line, 5, $arreglo_listado->[$x_operaciones]{'modulo'}, 	 	 	$f_text);
			$worksheet->write($head_line, 6, $arreglo_listado->[$x_operaciones]{'comprobante'}, 	$f_text);
		
			if ( $arreglo_listado->[$x_operaciones]{'linea_total'} eq 'total')
			{
				$fmto = $f_price_bold;
				$fmto_ppal = $formato_texto;
			} else{
				$fmto = $f_price;
				$fmto_ppal = $f_text;
			}	
			$worksheet->write($head_line, 7, $arreglo_listado->[$x_operaciones]{'importe'}, 		$fmto);

			$head_line += 1;
		}
		
		
		



	} # Fin del detalle de movimientos
		
	$head_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG " imprimoListadoFinanciero1 \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos
 
sub armoEncabezadoTablaMovimientos() {
    
    my $listado_html   		= shift;
	my $tipo_lis_movimiento = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	if ( $tipo_lis_movimiento eq 'FULL' ) {
		#==== Header de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotiz');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	#==== Header de la Columna Fecha Dolares
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dolares');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Dolares');
	my $atributos=undef;            
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $tipo_lis_movimiento eq 'FULL' ) {	
		#==== Header de la Columna Fecha Pesos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe.en.Pesos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}else{
		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha DA
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fechada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.DA.Sent');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Courier
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_courier');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nro. Courier');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
		
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
 }   	
 
 sub armoEncabezadoTablaClientesMovimientosResumen() {
    
    my $listado_html   		= shift;
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	    
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha Dolares
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dolares');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Dolares');
	my $atributos=undef;            
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
 } # armoEncabezadoTablaClientesMovimientosResumen
 
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}


sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
##	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
##	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));

	return $combotipo;
}

1;
