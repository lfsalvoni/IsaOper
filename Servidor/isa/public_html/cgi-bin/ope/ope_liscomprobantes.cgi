#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Recibo;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Cliente;
use Tango::Preliquidacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomprobantes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");

if (!($action))
	{$action = "articulos";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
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

	if ($action eq "articulos")
		{
			# Action que presenta la pantalla de filtros.
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formliscomprobantes);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Nro de Comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			#$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro'}	= $campoaux->gethtml();

			#==== Tipo de Comprobante

			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');

			

    		#==== Sucursal y Proveedor
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesProveedores(
																						 $forminput->getfield('id_sucursal')
																						,$forminput->getfield('proveedor'),
																						'id_sucursal', 'proveedor', 
																						'comprobantes', $usuario->getProperty('id_usuario'));
            #my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', $Tango::Config::tablaproveedores , $Tango::Config::campo_id_proveedor , $Tango::Config::campo_desc_proveedor, $forminput->getfield('proveedor'),'','');
			#$camposform->{'proveedor'}= $v_combo_proveedores->gethtml('Y');
			

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			#==== ChecBox
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','sin_comprobantes');
			$campoaux->setproperty('value','S');
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'sin_comprobantes'}	= $campoaux->gethtml();
			
			#==== Impresión

			my $v_combo_impresion	= &ArmoComboImpresion();
			$camposform->{'impresion'}	= $v_combo_impresion->gethtml('N');

			#==== Estado

			my $v_combo_estado	= &armoComboEstado('estado', '');
			$camposform->{'estado'}	= $v_combo_estado->gethtml('N');
			
			#==== Fecha Desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'} = $campoaux->gethtml();

			#==== Fecha Hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'} = $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantes . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}elsif ($action eq "filtrarops")
			{	
				my $tempform = Std::Template->new();
			
				$tempform->setruta($Ope::Config::formlisfiltroops);
				$tempform->setheaderhtml(0);
		
				my $camposform;
				my $validaciones="";
					
				#==== Nro Operacion
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','nro_ext_operacion');
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$atributos->{'size'}='10';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','natural');
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();

				#==== Campo tipocomp Oculto
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','tipocomp');
				$campoaux->setproperty('value',$forminput->getfield('tipocomp'));
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);

       			$camposform->{'tipocomp'} 	= $campoaux->gethtml();
				
				#==== Campo impresion Oculto
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','impresion');
				$campoaux->setproperty('value',$forminput->getfield('impresion'));
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);

       			$camposform->{'impresion'} 	= $campoaux->gethtml();
			
				#==== Campo tipo filtro Oculto
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','tipo_filtro');
				$campoaux->setproperty('value','F');
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);

       			$camposform->{'tipo_filtro'} 	= $campoaux->gethtml();
				
				my $v_combo_salida				= &armocombosalida('salida',    $forminput->getfield('salida'));
				$camposform->{'salida'}    		= $v_combo_salida->gethtml();				
				
				$camposform->{'txt_errores'}	= $txt_errores;			

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Listar');
				$camposform->{'boton'} 	= $campoaux->gethtml();


				$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantes . "?action=listar";

				my $campoaux = Std::HTMLObject->new();
				$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
		}		
	elsif ($action eq "listar")
		{		
			my $l_comprobante = $forminput->getfield('tipocomp');
		 	##  Ordenes de Compra	 
			if ( $l_comprobante eq "OC")
				{$pantalla=&listoOC($id_sucursal_input);}
			##  Comprobantes para aplicar
			elsif ($l_comprobante eq "REC" or $l_comprobante eq "NCI")
				{
				$pantalla=&listoComprobantes($l_comprobante, $id_sucursal_input);}
			##  Preliquidaciones	
			elsif ($l_comprobante eq "PL")
				{$pantalla=&listoPL($id_sucursal_input, $forminput->getfield('tipo_filtro'),
							$forminput->getfield('nro_ext_operacion'), $forminput->getfield('salida'));
			}elsif ($l_comprobante eq "PRO" or $l_comprobante eq "PRC")
				{$pantalla=&listoAdelantos($l_comprobante, $id_sucursal_input);
			} else
				{$pantalla="Tipo de Comprobante inválido";}			
		}
	elsif ($action eq "view")
		{
			# Ordenes de compra
			if  ($tipocomp_input eq "OC")
				 {$pantalla=&showOC($id_sucursal_input);}
			# Preliquidaciones	 
			elsif ($tipocomp_input eq "PL")
				{$pantalla=&showPL();}	
			# Pedidos de Venta.	
			elsif ($tipocomp_input eq "PED")
				{ 
					if ( $fac_input eq 'si') 
						{$pantalla=&showFAC();}			
					else
						{$pantalla=&showPED();}			
				}
			#elsif ($tipocomp_input eq "PL" and $kind_input eq "orden") 
			#	{$pantalla=&showPLFinal();}		
			else
				{$pantalla="Tipo de Comprobante inválido";}			
		}
	elsif ($action eq "imprimir")
		{
			if ($tipocomp_input eq "PL")
				{$pantalla=&imprimirPL();}	
			elsif ($tipocomp_input eq "PED")
				{ 
					my $resultado=&imprimirPED();
					$pantalla= "Archivo Generado! Para verlo haga <a href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
				}	
			else
				{$pantalla="Tipo de Comprobante inválido";}			
		}	
	elsif ($action eq "borrar_items")
		{
			my $l_items				= $forminput->getfield('borraritem');
			my $id_preliquidacion 	= $forminput->getfield('h_id_preliquidacion');
			my $id_operacion 		= $forminput->getfield('h_id_operacion');
			$Std::Config::debugging_digikol->ShowOnDebug('id_preliquidacion: ' . $id_preliquidacion . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('id_operacion: ' . $id_operacion . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('ITEMS: ' . $l_items . '<br>');
			my $obj_preliq	= Tango::Preliquidacion->new($conexionbd->conexion(),$id_preliquidacion);
			my $errores = "";
			
			### Chequeo que no tenga pedidos generados
			if  ( $obj_preliq->existePED() eq 'Y')
			{
				## No puedo borrar los items
				$errores .= "La preliquidación tiene asociado un pedido. Cancelarlo primero. <br>";
			}else{
				##  Desaplicar los items seleccionados
				if ($l_items ne "") {
				
					my $i = -1;
					foreach $i (split(',', $l_items )) {
					
						$Std::Config::debugging_digikol->ShowOnDebug('Item a desaplicar -> h_tipo_item_' . $i . "<br> ");            
						$Std::Config::debugging_digikol->ShowOnDebug('Item a desaplicar -> ' . $forminput->getfield('h_id_item_' . $i) . "<br> ");            
						$errores .= $obj_preliq->DesAplicoItemPreliquidacion(
													$forminput->getfield('h_tipo_item_' . $i),
													$forminput->getfield('h_parada_' . $i),
													$forminput->getfield('h_linea_' . $i),
													$forminput->getfield('h_id_item_' . $i),
													$forminput->getfield('h_id_sucursal_item_' . $i),
													$forminput->getfield('h_tipo_comp_' . $i),
													$forminput->getfield('h_nro_comp_' . $i),
													);			

					}
				}else
					{$errores .="No hay items seleccionados para borrar";}	
			}			
			if ($errores) {
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante el borrado de los item:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para ir a la pantalla de consulta de la preliquidacion <a href=\"" . $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=PL&nro=" . $id_preliquidacion .  "\">Click Aquí</a>";
			} else {
				$pantalla = "El item se ha desaplicado con éxito.";
				$pantalla .= "<br><br>Para ir a la pantalla de consulta preliquidacion <a href=\"" . $Ope::Config::cgiliscomprobantes. "?action=view&tipocomp=PL&nro=" . $id_preliquidacion .  "\">Click Aquí</a>";
				if ($id_operacion) {
					$pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion . "\">Click Aquí</a>";
				}
			}			
		}	
	elsif ($action eq "viewlinea")
		{			
			if ($tipocomp_pago eq "OP" or $tipocomp_pago eq "NC")
				{$pantalla=&showOP($tipocomp_pago);}	
			elsif ($tipocomp_input eq "OC")
				{$pantalla=&showLineaOC($id_sucursal_input);}
			else
				{$pantalla="Tipo de Comprobante inválido";}			
		}
	else
		{my $pantalla = "Acción Inválida";}
		

	  if (($action eq "imprimir" and $tipocomp_input eq "PL" ) or	$forminput->getfield('salida') eq 'EX') 
	  {
			print $pantalla ;

	 } else {
        #===== ARMO PANTALLA

    	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	     if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
	     $mensaje->setusuario($usuario);
    	 $mensaje->settitulo('Listados de Comprobantes');
	     $mensaje->setcuerpo($pantalla);
    	 $mensaje->mostrar();
	}
    return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $forminput		= shift;

	 $Std::Config::debugging_digikol->ShowOnDebug('FORMNAME: ' . $forminput->getfield('formname') . '<br>');
	my $txt_errores="";
	
	if ($nextaction eq "alta")
	{
	 $nextaction = 'alta';
	 return $action, $txt_errores;
	}elsif ($nextaction eq "listar")
		{
			if ( $forminput->getfield('tipocomp') eq 'PL' && $forminput->getfield('impresion') eq 'F' && $forminput->getfield('tipo_filtro') ne 'F'){
				$nextaction = 'filtrarops';
				return $nextaction, $txt_errores;
			}	
		}

   return $nextaction, $txt_errores;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}

sub listoOC {

	my $id_sucursal	= shift;
	
	my $pantalla = ""; 
			
	my $fechaaux = Std::Fecha->new();
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_oc_cab_tango.N_ORDEN_CO, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_oc_cab_tango.FEC_EMISIO', 'FEC_EMISIO') . ", ";
	$queryst.=" isa_proveedores_tango.NOM_PROVEE ";
	$queryst.="FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacab_oc . " isa_oc_cab_tango, ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . "	isa_proveedores_tango ";
#	if ($forminput->getfield('operacion') ne "")
#		{
#			$queryst.="  , isa_operaciones_items ";
#		}
	$queryst.="WHERE isa_oc_cab_tango.cod_provee		= isa_proveedores_tango.cod_provee ";

    
    if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
		{
			$queryst.="  AND isa_proveedores_tango.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
		}

	if ($forminput->getfield('nro') ne "")
		{
			my $numero_actual = Std::Numero->new($forminput->getfield('nro'));
			$queryst.="  AND isa_oc_cab_tango.N_ORDEN_CO = '" . " " . $numero_actual->CerosIzquierda(12) . "' ";
		}
#    if ( $forminput->getfield('operacion') ne "")
#		{
#			$queryst.=" AND  isa_oc_cab_tango.N_ORDEN_CO = isa_operaciones_items.id_oc_tango COLLATE Latin1_General_BIN";
#		}
	if ($forminput->getfield('fecha_desde') ne "")
		{
			 my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			 if ($fecha_desde->esValida())
				 	{$queryst.="  AND isa_oc_cab_tango.FEC_EMISIO >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		}

	if ($forminput->getfield('fecha_hasta') ne "")
		{
			 my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			 if ($fecha_hasta->esValida())
				 	{$queryst.="  AND isa_oc_cab_tango.FEC_EMISIO <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		}

	$queryst.=" ORDER BY isa_oc_cab_tango.N_ORDEN_CO ";
	$Std::Config::debugging_digikol->ShowOnDebug('liscomprobantes -- Query : listoOC --> ' . $queryst . '<br>');
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();


    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de OC
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_oco');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro OC.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_proveedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Emisión');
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

    $listado_html .= "</tr>\n";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {

		my $obj_oc	= Tango::OC->new($conexionbd->conexion(), 
						$id_sucursal, $arreglocomprobantes->[$x_comprobantes]{'N_ORDEN_CO'});
				
		# Agrego esta linea para poder tener el dato de la operacion
		my $oc_operacion = $obj_oc->GetOperacion();
		my $obj_op	= Ope::Operacion->new($conexionbd->conexion(),$oc_operacion);
		my $buque = Ope::Buque->new($conexionbd->conexion(),$obj_op->getProperty('id_buque'));
	    my $operacion_completa = $obj_op->getProperty('nro_ext_operacion') . " - " . 
									$buque->getProperty('nombre');
        ####

	    $listado_html .= "<tr>\n";
	    
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_oc_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_ORDEN_CO'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	    #==== Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_operacion' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$operacion_completa);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','prov_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FEC_EMISIO'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_oc->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			 	

			    $listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;
}

sub listoComprobantes {
	
	my $t_comp		= shift;
	my $id_sucursal = shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();

	my $queryst="";
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	
	$queryst.="SELECT ";
	$queryst.="  isa_recibos_tango.T_COMP, ";
	$queryst.="  isa_recibos_tango.N_COMP, ";
	$queryst.="  isa_recibos_tango.UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_recibos_tango.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="  isa_recibos_tango.COD_CLIENT, ";
	$queryst.="  isa_clientes_tango.RAZON_SOCI + ' (' + isa_clientes_tango.COD_CLIENT COLLATE Modern_Spanish_CI_AI + ')' desc_cliente ";
	$queryst.=" FROM ";
	$queryst.=	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos .	" isa_recibos_tango , ";
	$queryst.=  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " isa_clientes_tango ";
	$queryst.=" WHERE  T_COMP	 =  '" . $t_comp . "' " ;
	###$queryst.="   AND LEYENDA	 != ''";
	$queryst.="   AND isa_recibos_tango.COD_CLIENT = isa_clientes_tango.COD_CLIENT";
	
	if ($forminput->getfield('nro') ne "")
		{
			$queryst.="  AND isa_recibos_tango.N_COMP like '%" . $forminput->getfield('nro') . "%' ";
		}

	if ($forminput->getfield('fecha_desde') ne "")
		{
			 my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			 if ($fecha_desde->esValida())
				 	{$queryst.="  AND isa_recibos_tango.FECHA_EMIS >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		}

	if ($forminput->getfield('fecha_hasta') ne "")
		{
			 my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			 if ($fecha_hasta->esValida())
				 	{$queryst.="  AND isa_recibos_tango.FECHA_EMIS <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		}

	$queryst.=" ORDER BY isa_recibos_tango.N_COMP ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de Recibo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_oco');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro Comprobante');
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

	#==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fec.Emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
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
	
	#==== Header de la Columna Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Operación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Usuario
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario');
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

    $listado_html .= "</tr>\n";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
		my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion(), $id_sucursal, 
											$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
		### Me fijo cual es el estado y si está Aplicado muestro la operación.
		my $nro_ext_operacion_aux = "";
		if ( $obj_recibo->getProperty('estado') eq 'APL')
		{
			my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $obj_recibo->getProperty('id_operacion'));
			$nro_ext_operacion_aux = $operacionaux->getProperty('nro_ext_operacion');
		}
		
	    $listado_html .= "<tr>\n";
	    
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . "." .$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cliente_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'desc_cliente'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getProperty('desc_estado'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','operacion_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$nro_ext_operacion_aux);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getProperty('usuario_alta'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			 	

		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;
}

sub listoAdelantos {
	
	my $t_comp		= shift;
	my $id_sucursal = shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();

	my $queryst="";
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	my $prestador_aux ="";
	
	$Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR PANTALLA : ' . $forminput->getfield('proveedor') . " --- "  . '<br>');
	$queryst.="SELECT ";
	$queryst.="  isa_cpa_comp.T_COMP, ";
	$queryst.="  isa_cpa_comp.N_COMP, ";
	$queryst.="  isa_cpa_comp.UNIDADES, ";
	$queryst.="  isa_cpa_comp.COTIZACION, ";
	$queryst.="  isa_cpa_comp.COD_CLASIF, ";
	$queryst.="  isa_cpa_comp.ESTADO, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_cpa_comp.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="  isa_cpa_comp.COD_PROVEE, ";
	$queryst.="  isa_provees.NOM_PROVEE + ' (' + isa_provees.COD_PROVEE COLLATE Modern_Spanish_CI_AI + ')' desc_provee ";
	$queryst.=" FROM ";
	$queryst.=	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa .	" isa_cpa_comp , ";
	$queryst.=  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " isa_provees ";
	$queryst.=" WHERE  T_COMP	 =  '" . $t_comp . "' " ;
	###$queryst.="   AND LEYENDA	 != ''";
	$queryst.="   AND isa_cpa_comp.COD_PROVEE = isa_provees.COD_PROVEE ";
	
	if ($forminput->getfield('nro') ne "")
		{
			$queryst.="  AND isa_cpa_comp.N_COMP like '%" . $forminput->getfield('nro') . "%' ";
		}
	
	if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne '0')
		{
			
			$prestador_aux = Ope::Prestador->new($conexionbd->conexion(), $id_sucursal, $forminput->getfield('proveedor'));
			$queryst.="  AND isa_cpa_comp.COD_PROVEE = '" .  $prestador_aux->getProperty('cod_ext_proveedor') . "' ";
		}	
		
	if ($forminput->getfield('estado') ne "")
		{
			$queryst.="  AND isa_cpa_comp.ESTADO = '" .  $forminput->getfield('estado') . "' ";
		}		

	if ($forminput->getfield('fecha_desde') ne "")
		{
			 my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			 if ($fecha_desde->esValida())
				 	{$queryst.="  AND isa_cpa_comp.FECHA_EMIS >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		}

	if ($forminput->getfield('fecha_hasta') ne "")
		{
			 my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			 if ($fecha_hasta->esValida())
				 	{$queryst.="  AND isa_cpa_comp.FECHA_EMIS <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		}

	$queryst.=" ORDER BY isa_cpa_comp.COD_CLASIF, isa_cpa_comp.COD_PROVEE ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de Adelanto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_proprc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_proveedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fec.Emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cotizacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cotizacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Cotizacion');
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
	
	#==== Header de la Columna Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Operación');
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

    $listado_html .= "</tr>\n";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
		my $adelantoaux = Tango::Adelanto->new($conexionbd->conexion(), $id_sucursal,
									$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
									$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
									$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				
	    $listado_html .= "<tr>\n";
	    
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . 
								"." .$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','provee_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'desc_provee'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Importe
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cotiz' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'ESTADO'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','operacion_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

			
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$adelantoaux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			 	

		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;
}
sub armoComboEstado(){

	my $campo	     		= shift;
	my $tipo_selected		= shift;
	
	
	if (!$tipo_selected)
		{$tipo_selected = ' ';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($campo,$tipo_selected);
	
	
	$combotipomoneda->addopcion(''   	,'');
	$combotipomoneda->addopcion('CTA'   ,'A cuenta');
	$combotipomoneda->addopcion('IMP'   ,'Imputados');
	
	
	return $combotipomoneda;

}

sub armoEncabezadoPreliquidacionesExcel() {
	
	my $p_sep_campo     	= shift;
	my $p_sep_registro  	= shift;
	my $nro_ext_operacion	= shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=DetPreliqXOperacion.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . $p_sep_campo .  "Detalle de Comprobantes de preliquidaciones de la operación " . $nro_ext_operacion  . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Operacion"		        . $p_sep_campo ;
	$txt_encabezado .= "Preliquidación"	        . $p_sep_campo ;
    $txt_encabezado .= "Cliente"	            . $p_sep_campo ;
	$txt_encabezado .= "Comprobante"           	. $p_sep_campo ;
	$txt_encabezado .= "Item" 			     	. $p_sep_campo ;
	$txt_encabezado .= "Parada"           	    . $p_sep_campo ;
	$txt_encabezado .= "Proveedor"         	    . $p_sep_campo ;
	$txt_encabezado .= "Importe"           	    . $p_sep_campo ;
	
	return $txt_encabezado;		
}

sub armoDetallePreliquidaciones(){
    
    my $sep_campo           = shift;
	my $sep_registro        = shift;
	my $id_sucursal			= shift;
	my $nro_ext_operacion   = shift;
    my $preliquidacion        = shift;
    my $nombre_cliente      = shift;
    my $tipo_comp           = shift;
    my $nro_comp 	        = shift;
	my $item	 	        = shift;
	my $parada	 	        = shift;
	my $provee	 	        = shift;
	my $importe 	        = shift;
    
    my $txt_detalle = "";

    my $numero = Std::Numero->new($importe);
    my $t_importe = $numero->FormatoNumero('decimal');    

	if ( $provee eq '&nbsp' ){
		$provee = "";
	}	
    
    $txt_detalle   .= $sep_registro;
    $txt_detalle	.= $nro_ext_operacion   . $sep_campo;
   	$txt_detalle	.= $preliquidacion      . $sep_campo;
   	$txt_detalle	.= $nombre_cliente      . $sep_campo;
   	$txt_detalle	.= $tipo_comp  . "." . $nro_comp         . $sep_campo;
   	$txt_detalle	.= $item	            . $sep_campo;
	$txt_detalle	.= $parada      	    . $sep_campo;
	$txt_detalle	.= $provee   	        . $sep_campo;
	$txt_detalle	.= $t_importe           . $sep_campo;
	
    return $txt_detalle;
    
}
	
sub listoPL {
	
	my $id_sucursal			= shift;
	my $tipo 				= shift;
	my $nro_ext_operacion	= shift;
	my $salida				= shift;
	
	my $listado_html = "";
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	if ( $tipo eq 'F' ){
		# impresión detallada de la preliquidacion
		my $queryst="";
		$queryst.= "SELECT ";
		$queryst.= " substring( ioc.nro_ext_operacion, 5,2) + substring(ioc.nro_ext_operacion, 1,4) , ";
		$queryst.= " ioc.nro_ext_operacion, ioc.id_operacion, ipd.id_sucursal, "; 
		$queryst.= " ipd.id_preliquidacion, cli.desc_cliente,ipd.tipo_comp, ipd.nro_comp,  ";
		$queryst.= " ii.descripcion as desc_item, ipd.parada, ipd.cod_provee, ipd.importe_liq as importe";
		$queryst.= " FROM isa_operaciones_cab ioc, " ;
		$queryst.= " isa_preliquidaciones_cab ipc, "; 
		$queryst.= " isa_preliquidaciones_det ipd, ";
		$queryst.=  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " isa_clientes_tango cli , ";
		$queryst.= " isa_items ii ";
		$queryst.= " WHERE 1=1 ";
		if ( $nro_ext_operacion ne "")
			{$queryst.="  AND ioc.nro_ext_operacion = '" . $nro_ext_operacion . "' ";}			
		$queryst.= " AND ipc.id_operacion = ioc.id_operacion ";
		$queryst.= " AND ipc.id_cliente	= cli.ID_GVA14 ";
		$queryst.= " AND  ipc.id_preliquidacion = ipd.id_preliquidacion ";
		$queryst.= " AND ipd.id_item		    = ii.id_item ";
		$queryst.= " AND ipc.id_sucursal		= ii.id_sucursal ";
		$queryst.= " UNION ";
		$queryst.= " SELECT  ";
		$queryst.= " substring( ioc.nro_ext_operacion, 5,2) + substring(ioc.nro_ext_operacion, 1,4) , ";
		$queryst.= " ioc.nro_ext_operacion, ioc.id_operacion, ipa.id_sucursal, ";
		$queryst.= " ipa.id_preliquidacion, cli.desc_cliente , '', '', ";
		$queryst.= "  ii.descripcion as desc_item, '', '', importe ";
		$queryst.= " FROM isa_operaciones_cab ioc, ";
		$queryst.= " isa_preliquidaciones_cab ipc, ";
		$queryst.= " isa_preliquidaciones_aju ipa, ";
		$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . "  isa_clientes_tango cli , ";
		$queryst.= " isa_items ii ";
		$queryst.= " WHERE 1=1 ";
		if ( $nro_ext_operacion ne "")
			{$queryst.="  AND ioc.nro_ext_operacion = '" . $nro_ext_operacion . "' ";}			
		$queryst.= " AND ipc.id_operacion = ioc.id_operacion ";
		$queryst.= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
		$queryst.= " AND ipa.id_cliente	       = cli.ID_GVA14 ";
		$queryst.= " AND ipa.id_item		   = ii.id_item ";
		$queryst.= " AND ipc.id_sucursal	   = ii.id_sucursal ";

##		$queryst.="  ORDER BY nro_ext_operacion, id_preliquidacion ";
		$queryst.="  ORDER BY substring( ioc.nro_ext_operacion, 5,2) + substring(ioc.nro_ext_operacion, 1,4) desc ";

		$Std::Config::debugging_digikol->ShowOnDebug('Query detallado ... : ' . $queryst . '<br>');
		my $querypreliquidaciones		= Std::Query->new($conexionbd->conexion());
		$querypreliquidaciones->querymultiple($queryst);
		my $arreglopreliquidaciones	= $querypreliquidaciones->getfilas();
		my $cantpreliquidaciones   	= $querypreliquidaciones->getcantfilas();
		
		if ( $salida eq 'EX') {
	    # Imprime el header al excel
			$listado_html .= &armoEncabezadoPreliquidacionesExcel($sep_campo, $sep_registro, $nro_ext_operacion);
		} else {  
			$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width =\"95%\">\n";
			$listado_html .= "<tr>\n";
		
			#==== Header de la Columna Operacion
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Op/Preliq');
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
		
			#==== Header de la Columna Comprobante
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_comp_provee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Comprobante');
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
		
			#==== Header de la Columna Parada
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_parada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Parada');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Proveedor
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_provee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Proveedor');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Preliquidado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Preliquidado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			$listado_html .= "</tr>\n";
		}
		$Std::Config::debugging_digikol->ShowOnDebug('Antes del ciclio..... <br>');
		for (my $x_preliquidaciones=0; $x_preliquidaciones<$cantpreliquidaciones; $x_preliquidaciones++)
		{
			if ( $salida ne 'EX' ){
				$listado_html .= "<tr>\n";	
			}
		    my $operacion_aux	= Ope::Operacion->new($conexionbd->conexion(), $arreglopreliquidaciones->[$x_preliquidaciones]{'id_operacion'});					
			my $parada_item = $operacion_aux->GetDatosParada('', $arreglopreliquidaciones->[$x_preliquidaciones]{'parada'});

			my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion());					
			my $desc_provee = "&nbsp";
			if ( $arreglopreliquidaciones->[$x_preliquidaciones]{'cod_provee'} ){
				$proveedor_aux->getDatosFromCod($arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'},
												$arreglopreliquidaciones->[$x_preliquidaciones]{'cod_provee'});
				$desc_provee = $proveedor_aux->getProperty('descripcion');
			}
			
			if ( $salida eq 'EX' ){
				$listado_html .= &armoDetallePreliquidaciones(  $sep_campo, $sep_registro, 
																$arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'},
																$arreglopreliquidaciones->[$x_preliquidaciones]{'nro_ext_operacion'},
																$arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'}, 																	
                                                                $arreglopreliquidaciones->[$x_preliquidaciones]{'desc_cliente'},
                                                                $arreglopreliquidaciones->[$x_preliquidaciones]{'tipo_comp'},
                                                                $arreglopreliquidaciones->[$x_preliquidaciones]{'nro_comp'},
                                                                $arreglopreliquidaciones->[$x_preliquidaciones]{'desc_item'},
																$parada_item->{'desc_puerto'},
																$desc_provee,
																$arreglopreliquidaciones->[$x_preliquidaciones]{'importe'}
															);
			}else{														
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','operacion_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'nro_ext_operacion'} . '/' 
											. $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'} );
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		    
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','desc_cliente_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'desc_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		    
				#==== Detalle de la Columna Comprobante
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','comp_provee_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'tipo_comp'} . '.' 
		                                . $arreglopreliquidaciones->[$x_preliquidaciones]{'nro_comp'} );
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Detalle de la Columna Item
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','desc_item_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'desc_item'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Detalle de la Columna Parada
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','parada_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$parada_item->{'desc_puerto'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Detalle de la Columna Proveedor
		
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cod_provee_' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content', $desc_provee);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Detalle de la Columna Importe
				my $content="";
				my $numero = Std::Numero->new($arreglopreliquidaciones->[$x_preliquidaciones]{'importe'});
				$content=$numero->FormatoNumero('MONEDA');
		    
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importe' . $x_preliquidaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				$listado_html .= "</tr>\n";
			}	
		}    
		if ( $salida ne 'EX' ){
			$listado_html .= "</table>\n";	
		}else{
			$listado_html .= $sep_registro;
		}
	}else{	
	
		# Reporte Standard
		 $Std::Config::debugging_digikol->ShowOnDebug('Entro por el estandard ........... <br>');
		my $queryst="";
		
		my $fechaaux = Std::Fecha->new();
        
		$queryst.="SELECT ";
		$queryst.=" isa_preliquidaciones_cab.id_sucursal, ";
		$queryst.=" isa_preliquidaciones_cab.id_preliquidacion, ";
		$queryst.=" isa_preliquidaciones_cab.id_operacion , ";
		$queryst.=" ope.nro_ext_operacion as operacion, ";
		$queryst.=" cli.RAZON_SOCI as desc_cliente, ";
		$queryst.= $fechaaux->getSqlServerSelect('isa_preliquidaciones_cab.fecha_preliquidacion', 'fecha_preliquidacion');
		$queryst.=" FROM ";
		$queryst.="  isa_preliquidaciones_cab, ";
		$queryst.="  isa_operaciones_cab ope, ";
		$queryst.=  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " cli ";
		$queryst.=" WHERE 1=1 ";
		$queryst.=" AND   isa_preliquidaciones_cab.id_operacion = ope.id_operacion ";
		$queryst.=" AND   isa_preliquidaciones_cab.id_sucursal  = " . $id_sucursal;
		$queryst.=" AND   isa_preliquidaciones_cab.id_cliente   = cli." . 
								$Tango::Config::campo_id_cliente ;


		if ($forminput->getfield('nro') ne "")
			{
				$queryst.="  AND isa_preliquidaciones_cab.id_preliquidacion= '" . $forminput->getfield('nro') . "' ";
			}

		if ($forminput->getfield('fecha_desde') ne "")
			{
				 my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
				 if ($fecha_desde->esValida())
					 	{$queryst.="  AND isa_preliquidaciones_cab.fecha_preliquidacion >= '" . $fecha_desde->getFecha('DB') . "' ";}			
			}

		if ($forminput->getfield('fecha_hasta') ne "")
			{
				 my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
				 if ($fecha_hasta->esValida())
					 	{$queryst.="  AND isa_preliquidaciones_cab.fecha_preliquidacion <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
			}

		##$queryst.="  ORDER BY operacion, id_preliquidacion ";
		$queryst.="  ORDER BY substring(ope.nro_ext_operacion, 5,2) + substring(ope.nro_ext_operacion, 1,4) DESC ";
		

		$Std::Config::debugging_digikol->ShowOnDebug('Query en listo PLS: ' . $queryst . '<br>');
		my $querypreliquidaciones		= Std::Query->new($conexionbd->conexion());
		$querypreliquidaciones->querymultiple($queryst);
		my $arreglopreliquidaciones	= $querypreliquidaciones->getfilas();
		my $cantpreliquidaciones   	= $querypreliquidaciones->getcantfilas();

		    
		$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

			
		if ( $cantpreliquidaciones > 0 )
		{
			#==== Header de la Columna Operacion
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Op/Preliq');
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
			
			#==== Header de la Columna Preliquidado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Preliquidado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Liquidado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_liquidado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Liquidado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Desc Fecha
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_fecha');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Fecha Preliquidacion');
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
		my $query   = Std::Query->new($conexionbd->conexion());
	    my $tot_importe      = 0;
	    my $tot_liquidado = 0;
	    for (my $x_preliquidaciones=0; $x_preliquidaciones<$cantpreliquidaciones; $x_preliquidaciones++)
		{ 	
	        my $tiene_comprobantes = 'N';
		    if ($forminput->getfield('sin_comprobantes') eq "S"){
		                   
		            # Recupero el nuevo valor
		            my  $queryst  =""; 
		            $queryst .=" SELECT distinct 'Y' tiene_comprobantes ";
		            $queryst .=" FROM  isa_preliquidaciones_comprobantes";
		            $queryst .=" WHERE id_preliquidacion = " .  $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'}; 
		        
		        	$query->ejecuta($queryst);
		        
		        	my $query_rec = $query->queryrecord($queryst);
		            if ($query_rec->{'tiene_comprobantes'}) {
		                $tiene_comprobantes = "Y";
		            }

			}
		        # Va a tener valor N siempre que no venga con parametro SIN COMPROBANTES.
		        # Si viene con parametro SIN COMPROBANTES analizo si esa preliquidacion
		        # tiene algun comprobante asociado
	        if ($tiene_comprobantes eq "N" ) 
			{		
	            $listado_html .= "<tr>\n";
		    
		        	
	    		#==== Acumulo Totalizadores
	    		my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion(), 
									$arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'});
	    		my ($total_preliquidacion, $total_bonificacion) = $preliqaux->ImporteTotalPreLiquidacion();
	    		$Std::Config::debugging_digikol->ShowOnDebug('Liquidacion: ' . $total_preliquidacion . '<br>');
	    		$tot_importe        += $total_preliquidacion;
		    		
		    
	    		#==== Detalle de la Columna Operacion
	    		my $tag = Std::HTMLObject->new();
	    		$tag->setproperty('tipo','celda');
	    		$tag->setproperty('name','operacion_' . $x_preliquidaciones);
	    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	    		$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'operacion'} . '/' 
	    		                            . $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'} );
	    		my $atributos=undef;
	    		$tag->setproperty('atributos',$atributos);
	    		$listado_html.=$tag->gethtml();
	    
	           	#==== Detalle de la Columna Operacion
	    		my $tag = Std::HTMLObject->new();
	    		$tag->setproperty('tipo','celda');
	    		$tag->setproperty('name','desc_cliente_' . $x_preliquidaciones);
	    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	    		$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'desc_cliente'});
	    		my $atributos=undef;
	    		$tag->setproperty('atributos',$atributos);
	    		$listado_html.=$tag->gethtml();
	    
		    		#==== Detalle de la Columna Importe
		    		my $content="";
		    		my $numero = Std::Numero->new($total_preliquidacion);
		    		$content=$numero->FormatoNumero('MONEDA');
		    
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','importe' . $x_preliquidaciones);
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		    		$tag->setproperty('content',$content);
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		            #==== Detalle de la Columna Liquidado
		    		my $content="";
		    		# my $liquidadoxpreliq = $preliqaux->getImporteComprobantesAplicados(
												# $arreglopreliquidaciones->[$x_preliquidaciones]{'id_operacion'}, 
												# $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'});
					my $nro_pedido = "";
					my $obj_ped;
					my $total_facturado = 0;
					if ($preliqaux->existePED() eq 'Y')
					{
						$nro_pedido	= $preliqaux->getNroPedido();
						$obj_ped	= Tango::PED->new( $conexionbd->conexion(),
											$preliqaux->getProperty('id_sucursal'),
											$nro_pedido);
						if ($obj_ped->existenFACTs() eq 'Y')
						{
							$total_facturado		= $obj_ped->getTotalFacturas();	
						}
					}	
		    		#$tot_liquidado = $tot_liquidado + $liquidadoxpreliq;
					$tot_liquidado = $tot_liquidado + $total_facturado;
		    		my $numero = Std::Numero->new($total_facturado);
		    		$content=$numero->FormatoNumero('MONEDA');
		    
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','liquidado_' . $x_preliquidaciones);
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		    		$tag->setproperty('content',$content);
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		    		
		    		#==== Detalle de la Columna Fecha
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','fecha_' . $x_preliquidaciones);
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		    		$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'fecha_preliquidacion'});
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		    		#==== Detalle de la Columna Acciones
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','acciones_' . $x_preliquidaciones);
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		    		$tag->setproperty('content', $preliqaux->getBotoneraPreLiquidacion('',$arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'}) );
		    		
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		    	   $listado_html .= "</tr>\n";
		    	 }
		    	 
		        }	 
		    	 
		        if ($cantpreliquidaciones == 0){
		    		$listado_html .= "No hay comprobantes.";
		    	}
		    	else
		    	{
		            $listado_html .= "<tr>\n";
		    
		    	   
		    		#==== Pie de la Columna Nro Operacion
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','fin_operacion');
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
		    		
		    
		    		#==== Detalle de la Columna Importe
		    		my $content="";
		    		my $numero = Std::Numero->new($tot_importe);
		    		$content=$numero->FormatoNumero('MONEDA');
		    
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','fin_importe');
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		    		$tag->setproperty('content',$content);
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		            #==== Pie columna Liquidado
		    		my $content="";
		    		my $numero = Std::Numero->new($tot_liquidado);
		    		$content=$numero->FormatoNumero('MONEDA');
		    
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','fin_liquidado');
		    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		    		$tag->setproperty('content',$content);
		    		my $atributos=undef;
		    		$tag->setproperty('atributos',$atributos);
		    		$listado_html.=$tag->gethtml();
		    
		    		#==== Detalle de la Columna fecha
		    		my $tag = Std::HTMLObject->new();
		    		$tag->setproperty('tipo','celda');
		    		$tag->setproperty('name','fin_fecha');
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
}

sub showOC {

	my $id_sucursal	= shift;
	my $pantalla="";
	
	  $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showOC, nro sucursal: ' . $id_sucursal . ' <br>');

	my $obj_oc	= Tango::OC->new($conexionbd->conexion(),$id_sucursal, $nro_input);
			
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultaoc);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_oc'} = '';
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_oc'} = $obj_oc->getBotonera('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		}	
			
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);	
	$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');		
	$camposform->{'nro'}	= $obj_oc->getProperty('N_ORDEN_CO');
	$camposform->{'fecha'}	= $obj_oc->getProperty('FEC_EMISIO');

    my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion(), $id_sucursal);					
	$proveedor_aux->getDatosFromCod($id_sucursal, $obj_oc->getProperty('COD_PROVEE'));
	
	$camposform->{'proveedor'}	= $proveedor_aux->getProperty('descripcion');
	$camposform->{'tabla'}	= $obj_oc->getTablaItems($tipo_input);
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}
sub showPED {

	my $pantalla="";

	my $obj_ped			= Tango::PED->new($conexionbd->conexion(), $id_sucursal_input, $nro_input);
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);		
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultaped);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_ped'} = $obj_ped->getBotonera('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_ped'} = $obj_ped->getBotonera('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		}	
	
	$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');	
	$camposform->{'nro'}			= $obj_ped->getProperty('NRO_PEDIDO');
	$camposform->{'fecha'}			= $obj_ped->getProperty('FECHA_PEDI');
	$camposform->{'buque'}			= $obj_ped->getProperty('BUQUE');
	$camposform->{'fechas'}			= $obj_ped->getProperty('FECHAS');
	$camposform->{'puerto'}			= $obj_ped->getProperty('PUERTO');
	my $numero = Std::Numero->new($obj_ped->getProperty('COTIZ'));
	$camposform->{'cotizacion'}		= $numero->FormatoNumero('MONEDA',3);

    my $cliente_aux	= Ope::Cliente->new($conexionbd->conexion());	
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal del pedido: ' .  $obj_ped->getProperty('id_sucursal') . ' <br>');
    $cliente_aux->setProperty('id_sucursal', $obj_ped->getProperty('id_sucursal'));
	$cliente_aux->getDatosFromCod($obj_ped->getProperty('COD_CLIENT'));
$Std::Config::debugging_digikol->ShowOnDebug('Cliente: ' .  $cliente_aux->getProperty('descripcion') . ' <br>');	
	$camposform->{'cliente'}	= $cliente_aux->getProperty('descripcion');
	$camposform->{'tabla'}	= $obj_ped->getTablaItems($tipo_input);
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}

sub showFAC {

	my $pantalla="";

	my $obj_ped	= Tango::PED->new($conexionbd->conexion(),$id_sucursal_input, $nro_input);
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);	
	
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultaped);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_ped'} = '';
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_ped'} = $obj_ped->getBotonera('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		}	
	
	$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');	
	$camposform->{'nro'}	= $obj_ped->getProperty('NRO_PEDIDO');
	$camposform->{'fecha'}	= $obj_ped->getProperty('FECHA_PEDI');
	$camposform->{'buque'}	= $obj_ped->getProperty('BUQUE');
	$camposform->{'fechas'}	= $obj_ped->getProperty('FECHAS');
	$camposform->{'puerto'}	= $obj_ped->getProperty('PUERTO');
	my $numero = Std::Numero->new($obj_ped->getProperty('COTIZ'));
	$camposform->{'cotizacion'}	= $numero->FormatoNumero('MONEDA',3);

    my $cliente_aux	= Ope::Cliente->new($conexionbd->conexion());					
	$cliente_aux->getDatosFromCod($obj_ped->getProperty('COD_CLIENT'), $id_sucursal_input);
	
	$camposform->{'cliente'}	= $cliente_aux->getProperty('descripcion');
	$camposform->{'tabla'}		= $obj_ped->getTablaFacturas();
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();	

	return $pantalla;
}
sub showPL {

	my $pantalla="";

    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showPL <br>');
	### Cargo el objeto preliquidación con el nro. ingresado
	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultapl);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";
	my $plancuentaaux;			   

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_pl'} = '';
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_pl'} = $obj_pl->getBotoneraPreLiquidacion('GRANDE');
			$camposform->{'boton_volver'} 	= &armoboton("Volver", 'BACK');
		}

	my $h_id_preliquidacion = Std::HTMLObject->new();	
	$h_id_preliquidacion->setproperty('tipo','hidden');
	$h_id_preliquidacion->setproperty('name','h_id_preliquidacion');
	$h_id_preliquidacion->setproperty('value',$obj_pl->getProperty('id_preliquidacion'));
	my $atributos=undef;
	$h_id_preliquidacion->setproperty('atributos',$atributos);

		
	my $h_id_operacion = Std::HTMLObject->new();	
	$h_id_operacion->setproperty('tipo','hidden');
	$h_id_operacion->setproperty('name','h_id_operacion');
	$h_id_operacion->setproperty('value',$obj_pl->getProperty('id_operacion'));
	my $atributos=undef;
	$h_id_operacion->setproperty('atributos',$atributos);
	
	my $h_id_sucursal = Std::HTMLObject->new();	
	$h_id_sucursal->setproperty('tipo','hidden');
	$h_id_sucursal->setproperty('name','h_id_sucursal');
	$h_id_sucursal->setproperty('value',$obj_pl->getProperty('id_sucursal'));
	my $atributos=undef;
	$h_id_sucursal->setproperty('atributos',$atributos);
       
	## Campo link
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty('href', $Ope::Config::cgicotizar. "?action=view&id=" . $obj_pl->getProperty('id_operacion'));
	$linktag->setproperty('content', 'Ir a Operación asociada');
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
	$camposform->{'link_operacion'} 	= $linktag->gethtml();
			
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $obj_pl->getProperty('id_sucursal'));
	
	my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
						$obj_pl->getProperty('id_sucursal'), $obj_pl->getProperty('id_cliente'));

	$camposform->{'id_sucursal'}	  	 		= $sucursal_aux->getProperty('nombre_sucursal') . " " . $h_id_sucursal->gethtml();
	$camposform->{'id_preliquidacion'}	    	= $obj_pl->getProperty('id_preliquidacion') . " " . $h_id_preliquidacion->gethtml();
	$camposform->{'fecha_preliquidacion'}		= $obj_pl->getProperty('fecha_preliquidacion');
    $camposform->{'id_operacion'}	        	= $obj_pl->getProperty('nro_ext_operacion') . " " . $h_id_operacion->gethtml();
    $camposform->{'desc_cliente'}	        	= $cliente_aux->getProperty('descripcion');
    
	my $operacionaux = Ope::Operacion->new($conexionbd->conexion(),$obj_pl->getProperty('id_operacion'));
	if ( $obj_pl->getProperty('parada_preliq')){
		my $arreglo_parada = $operacionaux->GetDatosParada('',$obj_pl->getProperty('parada_preliq'));
		$camposform->{'parada'}	        	= $arreglo_parada->{'desc_puerto'};
    }else{
		$camposform->{'parada'}	        	= "";
	}	
	
	if ( $obj_pl->getProperty('id_plancuentas'))
	{
			### traigo el depto del cliente
			$plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion(), $obj_pl->getProperty('id_plancuentas'));
			$camposform->{'tit_depto'}= "Depto cliente:";
			$camposform->{'nombre_depto_cli'} = $plancuentaaux->getNombreDeptoPlanCuentas($obj_pl->getProperty('id_depto_cli'));
	}else{
			$camposform->{'tit_depto'}= "";
			$camposform->{'nombre_depto_cli'} = "";
	}
    $camposform->{'tabla'}	= $obj_pl->getTablaComprobantesPreliquidacion('check');

	 #==== Boton Check
	 my $campoaux = Std::HTMLObject->new();	
	 $campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_check');
	$campoaux->setproperty('value','Check All');
	my $atributos=undef;
	$atributos->{'onclick'} ='checkAll(document.consultapl.borraritem); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
	#==== Boton Unckeck
    my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_uncheck');
	$campoaux->setproperty('value','UnCheck All');
	$atributos=undef;
	$atributos->{'onclick'} ='uncheckAll(document.consultapl.borraritem); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

	#==== Boton Borrar
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','submit');
	$campoaux->setproperty('name','boton_borrar');
	$campoaux->setproperty('value','Borrar Items');
	$camposform->{'boton_borrar'} 	= $campoaux->gethtml();
	$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantes . "?action=borrar_items";	
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}

sub imprimirPL {

	my $pantalla="";
	my $p_listado = "";

    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en ImprimirPL <br>');
    
    my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
    $p_listado .= $obj_pl->armoListadoExcel();
	
			
	#print $p_listado;
	
	return $p_listado;
}

sub imprimirPED {
	my $pantalla="";
	my $p_listado = "";

	  $Std::Config::debugging_digikol->ShowOnDebug('Estoy en ImprimirPED <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	my $obj_ped	= Tango::PED->new($conexionbd->conexion(),$id_sucursal_input, $nro_input);
	my $file_name = "PedidoVenta" . $obj_ped->getProperty('NRO_PEDIDO') . ".xls";
	open F_LOG, "> ../../log/generarPlanillaPedidoVenta.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 22);
	$worksheet->set_column(1, 1, 65);
	$worksheet->set_column(2, 2, 12);
	$worksheet->set_column(3, 3, 38);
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
    my $f_text_header = $workbook->add_format();
	$f_text_header->set_bold();
    $f_text_header->set_size(12);
    $f_text_header->set_align('left');
	$f_text_header->set_border(2);
	$f_text_header->set_border_color('black');
	
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(10);
	$f_price->set_align('right');
	$f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');
	
	# Create a format for the stock price
	my $header_f_price = $workbook->add_format();
	$header_f_price->set_bold();
	$header_f_price->set_size(12);
	$header_f_price->set_align('right');
	$header_f_price->set_num_format('0.00');
	$header_f_price->set_border(2);
	$header_f_price->set_border_color('black');
	$header_f_price->set_bg_color('silver');
	
	# Create a format for the stock price
    my $formato_texto = $workbook->add_format();
	$formato_texto->set_bold();
    $formato_texto->set_size(10);
    $formato_texto->set_align('left');
	$formato_texto->set_border(1);
	$formato_texto->set_border_color('black');

    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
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
		
	# Create a format for the stock price
    my $f_date_head2 = $workbook->add_format();
    $f_date_head2->set_bold();
    $f_date_head2->set_size(12);
    $f_date_head2->set_align('left');
    $f_date_head2->set_num_format('dd.mm.yyyy');
	$f_date_head2->set_border(2);
	$f_date_head2->set_border_color('black');
	
	## Para traer descripción del cliente
	my $cliente_aux	= Ope::Cliente->new($conexionbd->conexion());					
	$cliente_aux->getDatosFromCod($obj_ped->getProperty('COD_CLIENT'), $id_sucursal_input);
		
	my $head_line = 2;
	$worksheet->write($head_line, 0, 'PEDIDO DE VENTA '	   , $header);	
	$worksheet->write($head_line, 1, 	$obj_ped->getProperty('NRO_PEDIDO')    , $header);	
	$worksheet->write($head_line, 2, 'Fecha: '	   , $header);
	$worksheet->write($head_line, 3,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
	$worksheet->write($head_line, 4, ''	   , $header);
	
	$head_line += 2;	
	$worksheet->write($head_line, 0, 'Operación: '	   , $f_text_header);
	$worksheet->write($head_line, 1,  $obj_ped->getProperty('OPERACION') , $f_text_header);
	$worksheet->write($head_line, 2, 'Buque: '	   , $f_text_header);
	$worksheet->write($head_line, 3,  $obj_ped->getProperty('BUQUE')  , $f_text_header);
	$worksheet->write($head_line, 4,  ''  , $f_text_header);
	$head_line += 1;	
	$worksheet->write($head_line , 0,  'Fecha Pedido:'  , $f_text_header);
	$worksheet->write($head_line,  1,  $obj_ped->getProperty('FECHA_PEDI')  , $f_date_head2);
	$worksheet->write($head_line , 2,  'Fechas:'  , $f_text_header);
	$worksheet->write($head_line,  3,  $obj_ped->getProperty('FECHAS')  , $f_date_head2);
	$worksheet->write($head_line,  4,  ''  , $f_text_header);
	
	$head_line += 1;	
	$worksheet->write($head_line , 0,  'Cliente:'  , $f_text_header);
	$worksheet->write($head_line,  1,  	$cliente_aux->getProperty('descripcion')  , $f_text_header);
	$worksheet->write($head_line , 2,  'Puerto:'  , $f_text_header);
	$worksheet->write($head_line,  3,  $obj_ped->getProperty('PUERTO')  , $f_text_header);
	$worksheet->write($head_line,  4,  ''  , $f_text_header);
	
	$head_line += 1;	
	my $numero = Std::Numero->new($obj_ped->getProperty('COTIZ'));
	$worksheet->write($head_line , 0,  'Cotización:'  , $f_text_header);
	$worksheet->write($head_line,  1,  	$numero->FormatoNumero('MONEDA',3) , $f_text_header);
	$worksheet->write($head_line , 2,  ''  , $f_text_header);
	$worksheet->write($head_line,  3,  ''  , $f_text_header);
	$worksheet->write($head_line,  4,  ''  , $f_text_header);
	
	$head_line += 2;
	###my ($arreglo_listado, $cantoperaciones) = $obj_ped->GetDatosLineaPED();
	$obj_ped->getPedidoApi();
	$Std::Config::debugging_digikol->ShowOnDebug('imprimirPED- CantRenglones: ' . $obj_ped->getMaxLine() . ' <br>');
	
	my $v_estado = "";
	$worksheet->write($head_line, 0, 'Renglon',		$header);
	$worksheet->write($head_line, 1, 'Item', 		$header);
	$worksheet->write($head_line, 2, 'Importe',		$header);
	$worksheet->write($head_line, 3, 'Proformado' ,	$header);
	$worksheet->write($head_line, 4, 'Diferencia' ,	$header);
	
	my $total_liquidado 	= 0;
	my $total_proformado 	= 0;
	for (my $x_operaciones=1; $x_operaciones <= $obj_ped->getMaxLine(); $x_operaciones++)
	{
		$head_line = $head_line + 1;
		# my $articuloaux = Ope::Articulo->new( $conexionbd->conexion());
		# $articuloaux->getDatosArticuloFromTango($obj_ped->getProperty('id_sucursal'), 
												# $arreglo_listado->[$x_operaciones]{'COD_ARTICU'});
		my $operacionaux = Ope::Operacion->new($conexionbd->conexion());
		$operacionaux->getIdfromNroExterno($obj_ped->getProperty('OPERACION'));
		my $preliq_obj = Tango::Preliquidacion->new( $conexionbd->conexion(), $obj_ped->getIdPreliquidacion());
		$Std::Config::debugging_digikol->ShowOnDebug('ID_PRELIQUIDACION EN PEDIDO: ' . 
			$preliq_obj->getProperty('id_preliquidacion') . " --- "  . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('PARADA_PRELIQ: ' . $preliq_obj->getProperty('parada_preliq') . " --- "  . '<br>');	
		my $importe_proformado_item = $operacionaux->GetMontoProformadoxItem($obj_ped->getProperty('id_sucursal'),
															$obj_ped->getLineProperty('L_ID_ITEM', $x_operaciones), $preliq_obj->getProperty('parada_preliq'));	
		 $Std::Config::debugging_digikol->ShowOnDebug('Importe proformado Item: ' . $importe_proformado_item . ' <br>');
		$total_liquidado = $total_liquidado   + $obj_ped->getLineProperty('L_PRECIO', $x_operaciones);
		$total_proformado = $total_proformado + $importe_proformado_item;
		
		# Armo Linea
		# $worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'N_RENGLON'}, 	  	$f_text);
		# $worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'DESC'} . 
										 # $arreglo_listado->[$x_operaciones]{'DESC_ADIC'}	,	$f_text);
		# $worksheet->write($head_line, 2, $arreglo_listado->[$x_operaciones]{'PRECIO'}, 	 	 	$f_price);
		# $worksheet->write($head_line, 3, $importe_proformado_item, 	  							$f_price);
		# $worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'PRECIO'} - $importe_proformado_item, $f_price);
		
		# Armo Linea
		$worksheet->write($head_line, 0, $obj_ped->getLineProperty('L_RENGLON', $x_operaciones), 	  	$f_text);
		$worksheet->write($head_line, 1, $obj_ped->getLineProperty('L_R_DESC', $x_operaciones)	,	$f_text);
		$worksheet->write($head_line, 2, $obj_ped->getLineProperty('L_PRECIO', $x_operaciones), 	 	 	$f_price);
		$worksheet->write($head_line, 3, $importe_proformado_item, 	  							$f_price);
		$worksheet->write($head_line, 4, $obj_ped->getLineProperty('L_PRECIO', $x_operaciones) - $importe_proformado_item, $f_price);
		
	} # Fin del detalle de movimientos
		
	$head_line += 1;
	   
	$worksheet->write($head_line, 0, '',  				$f_text_header);
	$worksheet->write($head_line, 1, 'Totales',			$f_text_header);
	$worksheet->write($head_line, 2, $total_liquidado,	$header_f_price);
	$worksheet->write($head_line, 3, $total_proformado, $header_f_price);
	$worksheet->write($head_line, 4, $total_liquidado - $total_proformado, $header_f_price);	
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisGerenciales.cgi - listado Puertos\n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } 

sub showPLFinal {

	my $pantalla="";
	
    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en ShowPLFinal <br>');
    ### Cargo los datos de la preliquidacion cabecera.
    my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
    ### Cargo  los datos de la operación
	my $operacion	= Ope::Operacion->new($obj_pl->{'CONEXION'},$obj_pl->getProperty('id_operacion'));
	my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacion->getProperty('id_buque'));
	### Cargo en el arreglo puertos todos los que visitó el buque
	(my $arreglopuertos, my $cantpuertos, my $txt_errores ) = $operacion->GetDatosPuertosOperacion('', 'FECHA');
	
	
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formvisualprefinal);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";
	my $txt_errores="";
	## Seteo campos del form encabezado preliquidación
	$camposform->{'txt_errores'}	= $txt_errores;
	
	$camposform->{'id_preliquidacion'}		= $obj_pl->getProperty('id_preliquidacion');
	$camposform->{'fecha_preliquidacion'}	= $obj_pl->getProperty('fecha_preliquidacion');
	$camposform->{'cliente'}			= $obj_pl->getProperty('desc_cliente');
	$camposform->{'cotizacion'}				= $obj_pl->getProperty('cotizacion');
	$camposform->{'buque'}					= $obj_buque->getProperty('nombre');
	
	$camposform->{'tabla_puertos'}			= &armoTablaPuertosPreliq($arreglopuertos, $cantpuertos);
	##    $txt_listado	.= $arreglopuertos->[$x_puertos]{'puerto'}      . $sep_campo;
	### Armo tabla resumen de items de la preliquidación	
	my $queryst=" SELECT ";
	$queryst.=" ipd.id_preliquidacion, ";
	$queryst.=" ipc.id_operacion, ";
	$queryst.=" ipd.parada, ";
	$queryst.=" ipd.id_item, ";
	$queryst.=" ii.descripcion as desc_item , ";
	$queryst.=" sum(ipd.importe_liq) as importe_x_item, ";
	$queryst.=" sum(ipd.bonif_liq)   as bonif_x_item";
	$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_det ipd, isa_items ii " ;
	$queryst.=" WHERE ipd.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
	$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
	$queryst.=" AND   ipd.id_item             = ii.id_item " ;
	$queryst.= "AND   ipc.id_sucursal		  = ii.id_sucursal ";
	$queryst.=" GROUP BY ipc.id_operacion, ipd.parada, ipd.id_preliquidacion, ipd.id_item, ii.descripcion" ;
	$queryst.=" UNION ";
	$queryst.="SELECT ";
	$queryst.=" ipa.id_preliquidacion, ";
	$queryst.=" ipc.id_operacion, ";
	$queryst.=" '' parada, ";
	$queryst.=" ipa.id_item, ";
	$queryst.=" ii.descripcion as desc_item , ";
	$queryst.=" sum(ipa.importe) as importe_x_item, ";
	$queryst.=" 0  as bonif_x_item";
	$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_aju ipa, isa_items ii " ;
	$queryst.=" WHERE ipa.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
	$queryst.=" AND   ipa.id_preliquidacion   = ipc.id_preliquidacion " ;
	$queryst.=" AND   ipa.id_item             = ii.id_item " ;
	$queryst.= "AND   ipc.id_sucursal		  = ii.id_sucursal ";
	$queryst.=" GROUP BY ipc.id_operacion, ipa.id_preliquidacion, ipa.id_item, ii.descripcion" ;
	$Std::Config::debugging_digikol->ShowOnDebug('Query Preliquidacion: ' . $queryst . ' <br>');
	my $queryitemsliquidacion		= Std::Query->new($obj_pl->{'CONEXION'});
	$queryitemsliquidacion->querymultiple($queryst);
	my $arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
	my $cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();

	my $v_combo_items		= &armoComboItemsPreliq($arregloitemsliquidacion, $cantitemsliquidacion, $operacion);
	$camposform->{'tabla_items'}	= $v_combo_items->gethtml('N', '', 'value', 'asc');
	
	#==== Boton Subir
    my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_subir');
	$campoaux->setproperty('value','Subir');
	my $atributos = undef;		    
	$atributos->{'onclick'} ='moveUpList(document.visualprefinal.tabla_items); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_subir'} 	= $campoaux->gethtml();
			    
	#==== Boton bajar
    my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_bajar');
	$campoaux->setproperty('value','Bajar');
	$atributos->{'onclick'} ='moveDownList(document.visualprefinal.tabla_items); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_bajar'} 	= $campoaux->gethtml();
	
	#==== Boton top
    my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_top');
	$campoaux->setproperty('value','Arriba');
	$atributos->{'onclick'} ='moveArriba(document.visualprefinal.tabla_items); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_top'} 	= $campoaux->gethtml();
	
	#==== Boton bottom
    my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','button');
	$campoaux->setproperty('name','boton_bottom');
	$campoaux->setproperty('value','Abajo');
	$atributos->{'onclick'} ='moveAbajo(document.visualprefinal.tabla_items); ';
	$campoaux->setproperty('atributos',$atributos);
	$camposform->{'boton_bottom'} 	= $campoaux->gethtml();
	
	
	my $campoaux = Std::HTMLObject->new();
	$campoaux->setproperty('tipo','submit');
	$campoaux->setproperty('name','boton');
	$campoaux->setproperty('value','GuardarOrden');
	
	
	$camposform->{'boton'} 	= &armoboton("Volver", 'BACK') . ' ' .$campoaux->gethtml() ;

	$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=guardarOrden&id_preliquidacion=" . $obj_pl->getProperty('id_preliquidacion');
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();
	
	
	return $pantalla;
}

sub armoComboItemsPreliq { 
	
	my $arregloitemsliquidacion = shift;
	my $cantitemsliquidacion = shift;
	my $operacion	= shift;
	
	my $combotipo= Std::ComboOpciones->new('tabla_items', '', '', 'multiple', 25);

    for (my $x_itemsliq=0; $x_itemsliq<$cantitemsliquidacion; $x_itemsliq++)
	{ 	
		my $parada_rec = $operacion->GetDatosParada('', $arregloitemsliquidacion->[$x_itemsliq]{'parada'});
		    
		$combotipo->addopcion($arregloitemsliquidacion->[$x_itemsliq]{'id_item'},
					$arregloitemsliquidacion->[$x_itemsliq]{'desc_item'} . "(" . $parada_rec->{'desc_puerto'} 
					. ")  -  " . 	$arregloitemsliquidacion->[$x_itemsliq]{'importe_x_item'});
	}
		
	return $combotipo;
}

sub armoTablaPuertosPreliq { 
	my $arreglopuertos = shift;
	my $cantpuertos	= shift;

	my $listado_html	="";
    my $validaciones	="";

    $listado_html .= "<table border=1 cellpadding=1 cellspacing=1 width = \"99%\">\n";
	#==== Header de la Columna Rubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna SubRubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','fechas');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
        $listado_html .= "<tr>\n";
		
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arreglopuertos->[$x_puertos]{'puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Rubro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fechas_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arreglopuertos->[$x_puertos]{'entrada_real'} . '/' . $arreglopuertos->[$x_puertos]{'salida_real'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";
		
	}	
	$listado_html .= "</table>\n";
	
	return $listado_html;
} 
sub showLineaOC {

	my $id_sucursal	= shift;
	my $pantalla="";

    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showLineOC <br>');
    $Std::Config::debugging_digikol->ShowOnDebug('  Sucursal: ' . $id_sucursal . ' Parametros OC ' . $nro_input. ' Linea ' . $linea_input . ' <br>');
	my $obj_oc		= Tango::OC->new($conexionbd->conexion(),$id_sucursal, $nro_input);

	my $linea_oc	= $obj_oc->GetDatosLineaOC($linea_input);

    $Std::Config::debugging_digikol->ShowOnDebug('Cargué linea <br>' . $obj_oc->getProperty('COD_PROVEE'));
    
    my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion(), $id_sucursal);
	$proveedor_aux->getDatosFromCod($id_sucursal, $obj_oc->getProperty('COD_PROVEE'));

	my $obj_articulo = Ope::Articulo->new($conexionbd->conexion());
	$obj_articulo->getDatosArticuloFromTango($id_sucursal , $linea_oc->{'COD_ARTICU'});
			
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultalineaoc);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_oc'} = '';
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_oc'} = $obj_oc->getBotonera('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		}	
			
	my $content="";
	if ($tipo_input ne "popup")
	  	{
		  ### Seteo imagen para el boton Ver o Consultar
		  my $tagimgview	= Std::HTMLObject->new();		
		  $tagimgview->setproperty('tipo','img');
		  $tagimgview->setproperty('name','img_view');
		  $tagimgview->setproperty('alt','Ver Orden de Compra');
		  my $atributos=undef;
		  $atributos->{'height'}='25';
		  $atributos->{'border'}='0';
		  $tagimgview->setproperty('src',$Std::Theme::botonconsultar);
		  $tagimgview->setproperty('atributos',$atributos);
	
		  my $linktag = Std::HTMLObject->new();
		  $linktag->setproperty('tipo', 'link');
		  $linktag->setproperty('name', 'linkview');
		  $linktag->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=OC&id_sucursal=" . 
																		$id_sucursal . 	"&nro=" . $linea_oc->{'N_ORDEN_CO'});
		  $linktag->setproperty('content',$tagimgview->gethtml());
		  my $atributos=undef;
		  $linktag->setproperty('atributos',$atributos);

		  $content = $linea_oc->{'N_ORDEN_CO'} . " " .$linktag->gethtml();					
	  	}
	else
	    {$content = $linea_oc->{'N_ORDEN_CO'};}	
	  
	my $sucursal_aux = Ope::Sucursal->new( $conexionbd->conexion(), $id_sucursal); 
	$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');	  
	$camposform->{'nro'}	= $content;
	$camposform->{'fecha'}	= $obj_oc->getProperty('FEC_EMISIO');	
	$camposform->{'renglon'}	= $linea_oc->{'N_RENGL_OC'};
	$camposform->{'proveedor'}	= $proveedor_aux->getProperty('descripcion');
	$camposform->{'articulo'}	= $obj_articulo->getProperty('descripcion');

	
    $Std::Config::debugging_digikol->ShowOnDebug('Cargué OC ' . $obj_oc->getProperty('N_ORDEN_CO'));
    $Std::Config::debugging_digikol->ShowOnDebug('Cargué Linea ' . $linea_oc->{'N_RENGL_OC'});

	my $id_operacion=$obj_oc->GetOperacionLineaOC($linea_oc->{'N_RENGL_OC'});
    $Std::Config::debugging_digikol->ShowOnDebug(' id_operacion ' . $id_operacion);
	my $content="";
		
	if ($id_operacion)
		{
		  my $operacion = Ope::Operacion->new($conexionbd->conexion(),$id_operacion);

		  if ($tipo_input ne "popup")
		  	{
			  ### Seteo imagen para el boton Ver o Consultar
			  my $tagimgview	= Std::HTMLObject->new();		
			  $tagimgview->setproperty('tipo','img');
			  $tagimgview->setproperty('name','img_view');
			  $tagimgview->setproperty('alt','Ver Operacion');
			  my $atributos=undef;
			  $atributos->{'height'}='25';
			  $atributos->{'border'}='0';
			  $tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			  $tagimgview->setproperty('atributos',$atributos);
		
			  my $linktag = Std::HTMLObject->new();
			  $linktag->setproperty('tipo', 'link');
			  $linktag->setproperty('name', 'linkview');
			  $linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion);
			  $linktag->setproperty('content',$tagimgview->gethtml());
			  my $atributos=undef;
			  $linktag->setproperty('atributos',$atributos);
	
			  $content = $operacion->getProperty('nro_ext_operacion') . " " .$linktag->gethtml();					
		  	}
		  else
		    {$content = $operacion->getProperty('nro_ext_operacion');}
		}
	else
		{$content = "Sin asociar a una operación";}
	$camposform->{'operacion'}	= $content;

#	my $numero = Std::Numero->new($linea_oc->{'CAN_PEDIDA'});
#	$camposform->{'cant_pedida'}	= $numero->FormatoNumero('DECIMAL');
#
#	my $numero = Std::Numero->new($linea_oc->{'CAN_PENDIE'});
#	$camposform->{'cant_pendiente'}	= $numero->FormatoNumero('DECIMAL');

	my $numero = Std::Numero->new($linea_oc->{'PRECIO'});
	$camposform->{'precio'}	= $numero->FormatoNumero('MONEDA');

	my $numero = Std::Numero->new($linea_oc->{'PRECIO'} * $linea_oc->{'CAN_PEDIDA'});
	$camposform->{'total'}	= $numero->FormatoNumero('MONEDA');
	
	
	$camposform->{'tabla'}	= $obj_oc->getTablaFacturas($linea_input, $tipo_input, $permisos, $id_programa);
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}

#############################################################
# showOP:  No se usa - 30/06/2015
#############################################################
# sub showOP {

    # my $tipo_comp   = shift;
    
	# my $pantalla="";

    # $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showOP <br>');
    # $Std::Config::debugging_digikol->ShowOnDebug('  Parametros OC ' . $nro_input. ' Linea ' . $linea_input . ' <br>');
	# my $obj_oc		= Tango::OC->new($conexionbd->conexion(),$nro_input);

	# my $linea_oc	= $obj_oc->GetDatosLineaOC($linea_input);

    # $Std::Config::debugging_digikol->ShowOnDebug('Cargué linea <br>' . $obj_oc->getProperty('COD_PROVEE'));
    
    # my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion());
	# $proveedor_aux->getDatosFromCod($obj_oc->getProperty('COD_PROVEE'));

			
	# my $tempform = Std::Template->new();
	# $tempform->setruta($Ope::Config::formconsultaop);
	# $tempform->setheaderhtml(0);

	# my $camposform;
	# my $validaciones="";

	# $camposform->{'txt_errores'}	= $txt_errores;

	# if ($tipo_input eq "popup")
		# {
			# $camposform->{'botonera_oc'} = '';
			# $camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		# }
	# else
		# {
			# $camposform->{'botonera_oc'} = $obj_oc->getBotonera('GRANDE');
			# $camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		# }	
			
	# my $content="";
##	if ($tipo_input ne "popup")
##	  	{
##		  ### Seteo imagen para el boton Ver o Consultar
##		  my $tagimgview	= Std::HTMLObject->new();		
##		  $tagimgview->setproperty('tipo','img');
##		  $tagimgview->setproperty('name','img_view');
##		  $tagimgview->setproperty('alt','Ver Orden de Compra');
##		  my $atributos=undef;
##		  $atributos->{'height'}='25';
##		  $atributos->{'border'}='0';
##		  $tagimgview->setproperty('src',$Std::Theme::botonconsultar);
##		  $tagimgview->setproperty('atributos',$atributos);
##	
##		  my $linktag = Std::HTMLObject->new();
##		  $linktag->setproperty('tipo', 'link');
##		  $linktag->setproperty('name', 'linkview');
##		  $linktag->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=OC&nro=" . $linea_oc->{'N_ORDEN_CO'});
##		  $linktag->setproperty('content',$tagimgview->gethtml());
##		  my $atributos=undef;
##		  $linktag->setproperty('atributos',$atributos);
##
##		  $content = $linea_oc->{'N_ORDEN_CO'} . " " .$linktag->gethtml();					
##	  	}
##	else
	    # {$content = $linea_oc->{'N_ORDEN_CO'};}	
	       
	# $camposform->{'nro'}	= $content;
	# $camposform->{'fecha'}	= $obj_oc->getProperty('FEC_EMISIO');	
	# $camposform->{'renglon'}	= $linea_oc->{'N_RENGL_OC'};
	# $camposform->{'proveedor'}	= $proveedor_aux->getProperty('descripcion');
###	$camposform->{'articulo'}	= $obj_articulo->getProperty('descripcion');

	
    # $Std::Config::debugging_digikol->ShowOnDebug('Cargué OC ' . $obj_oc->getProperty('N_ORDEN_CO'));
    # $Std::Config::debugging_digikol->ShowOnDebug('Cargué Linea ' . $linea_oc->{'N_RENGL_OC'});

	# my $id_operacion=$obj_oc->GetOperacionLineaOC($linea_oc->{'N_RENGL_OC'});
    # $Std::Config::debugging_digikol->ShowOnDebug(' id_operacion ' . $id_operacion);
	# my $content="";
		
	# if ($id_operacion)
		# {
		  # my $operacion = Ope::Operacion->new($conexionbd->conexion(),$id_operacion);
	      # $content = $operacion->getProperty('nro_ext_operacion');
		# }
	# else
		# {$content = "Sin asociar a una operación";}
	# $camposform->{'operacion'}	= $content;
	
	# if ( $tipo_comp eq "OP" ){
	    # $camposform->{'tabla'}	= $obj_oc->getTablaOPs($linea_input, $tipo_input);
	# }else{    
		# $camposform->{'tabla'}	= $obj_oc->getTablaNCs($linea_input, $tipo_input);
	# }	
	# $tempform->setcampos($camposform);
	# $pantalla = $tempform->parsear();

	# return $pantalla;
# }

sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('OC','Ordenes de Compra');
	$combotipo->addopcion('PL','Preliquidaciones');
	$combotipo->addopcion('REC','Recibos');
	$combotipo->addopcion('NCI','Notas de Crédito Internas');
	$combotipo->addopcion('PRO','Pro');
	$combotipo->addopcion('PRC','Prc');

	return $combotipo;
}

sub ArmoComboImpresion {
	my $combotipo= Std::ComboOpciones->new('impresion','S'); 

	$combotipo->addopcion('S','Standard');
	$combotipo->addopcion('F','Detallado');
	
	return $combotipo;
}

sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

sub ArmoComboOperaciones {

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE isa_operaciones_cab.id_cliente			= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.id_estado	IN ('NO','OC','CU') ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('operacion');

    $combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
	    $Std::Config::debugging_digikol->ShowOnDebug('operacion en combo:' . $arreglooperacion->[$x_operacion]{'id_operacion'} . '<br>');
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},$arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . $arreglooperacion->[$x_operacion]{'nombre_cliente'} . " - " . $arreglooperacion->[$x_operacion]{'nombre_buque'});
	 }
        
	return $combotipo;
}
1;
