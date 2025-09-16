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
use Ope::Sucursal;
use Tango::Preliquidacion;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomprobantesprovee";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");

if (!($action))
	{$action = "articulos";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $varonload = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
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
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formliscomprobantesprovee);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
										$forminput->getfield('id_sucursal')); 
			#==== Campo sucursal
			($camposform->{'id_sucursal'},
			$camposform->{'proveedor'},
			$camposform->{'script_combos'},
			$varonload)= 
										$sucursal_aux->armoComboSucursalesProveedores(
										$forminput->getfield('id_sucursal'),
										$forminput->getfield('proveedor'),
										'id_sucursal', 
										'proveedor', 
										'comprobantes',
										$usuario->getProperty('id_usuario'));
			# my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', $Tango::Config::tablaproveedores , $Tango::Config::campo_id_proveedor , $Tango::Config::campo_desc_proveedor, $proveedor_input,'','');
			# $camposform->{'proveedor'}= "Proveedor: " . $v_combo_proveedores->gethtml('N');
			
					
			#==== Nro de Comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='14';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro'}	= $campoaux->gethtml();

			#==== Tipo de Comprobante

			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');

			#
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_operacion'}	= $campoaux->gethtml();
			
			
			
            #==== Proveedor
            # my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),
										# 'proveedor', $Tango::Config::tablaproveedores , 
										# $Tango::Config::campo_id_proveedor , 
										# $Tango::Config::campo_desc_proveedor, 
										# $forminput->getfield('proveedor'),'','');
			# $camposform->{'proveedor'}= $v_combo_proveedores->gethtml('Y');
			

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Buscar ');
			$camposform->{'boton'} 	= $campoaux->gethtml();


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
			
			$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantesprovee . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $l_comprobante = $forminput->getfield('tipocomp');
		 	##  Facturas proveedor
			if ( $l_comprobante eq "FAC")
				{$pantalla=&listoFAC();}
			##  NCs
			elsif ($l_comprobante eq "NC")
				{
				$pantalla=&listoComprobantes($l_comprobante);}
			else
				{$pantalla="Tipo de Comprobante inválido";}			
		}
	
	else
		{my $pantalla = "Acción Inválida";}
		

	if ($forminput->getfield('salida') eq 'EX') {
	    print $pantalla ;

	} else {
        #===== ARMO PANTALLA

    	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    if ($tipo_input eq "popup")
    		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Busqueda de comprobantes proveedores');
		$mensaje->setonload($varonload);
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

sub listoFAC {
	my $pantalla = ""; 
			
	my $fechaaux = Std::Fecha->new();
	my $operacionaux;
	my $queryst="";
	
	if ( $forminput->getfield('nro_operacion'))
	{
		# Cargo objeto.
		$operacionaux		= Ope::Operacion->new( $conexionbd->conexion());
		$operacionaux->getIdfromNroExterno($forminput->getfield('nro_operacion'));
	}
	
	
	
	my $queryst="";
	$queryst.=" SELECT id_sucursal, t_comp, n_comp, N_ORDEN_CO, desc_proveedor, ";
	$queryst.=" COD_PROVEE, total_factura,id_operacion, id_codigo_provee, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis') . " ";
	$queryst.="FROM ComprobantesFACsProvee() ";
	$queryst.="WHERE 1=1 ";
	 if ($forminput->getfield('id_sucursal') ne "" )
		{
			$queryst.="  AND id_sucursal = '" . $forminput->getfield('id_sucursal') . "' ";
		}
    if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
		{
			$queryst.="  AND id_codigo_provee = '" . $forminput->getfield('proveedor') . "' ";
		}

	if ($forminput->getfield('nro_operacion') ne "")
		{
			$queryst.="  AND id_operacion = '" . $operacionaux->getProperty('id_operacion') . "' ";
		}
	
	if ($forminput->getfield('nro') ne "")
		{
			$queryst.="  AND n_comp like '%" .  $forminput->getfield('nro') . "' ";
		}

	if ($forminput->getfield('fecha_desde') ne "")
		{
			 my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			 if ($fecha_desde->esValida())
				 	{$queryst.="  AND fecha_emis >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		}

	if ($forminput->getfield('fecha_hasta') ne "")
		{
			 my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			 if ($fecha_hasta->esValida())
				 	{$queryst.="  AND fecha_emis <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		}

	$queryst.=" ORDER BY id_sucursal, id_operacion, t_comp, n_comp";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query : ' . $queryst . '<br>');
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();


    my $listado_html	="";

    $listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de fac
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_fac');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro FAC');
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

	    # Agrego esta linea para poder tener el dato de la operacion
		if ( !$forminput->getfield('nro_operacion')){
			$operacionaux	= Ope::Operacion->new($conexionbd->conexion(),
										$arreglocomprobantes->[$x_comprobantes]{'id_operacion'});
		}	
		my $buque = Ope::Buque->new($conexionbd->conexion(),$operacionaux->getProperty('id_buque'));
	    my $operacion_completa = $operacionaux->getProperty('nro_ext_operacion') . " - " . $buque->getProperty('nombre');
        ####

	    $listado_html .= "<tr>\n";
	    # my $conexionbdRemCRM = Std::BD->conectoRemotoCRM();
	
		# my $reclamoaux= Crm::Reclamo->new( $conexionbdRemCRM->conexion());
		# $reclamoaux->setProperty('id_sucursal', 	$arreglocomprobantes->[$x_comprobantes]{'id_sucursal'});
		# $reclamoaux->setProperty('t_comp', 			$arreglocomprobantes->[$x_comprobantes]{'t_comp'});
		# $reclamoaux->setProperty('n_comp', 			$arreglocomprobantes->[$x_comprobantes]{'n_comp'});
		# $reclamoaux->setProperty('cod_provee',		$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		
		my $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;
		# ( my $v_reclamo, my $v_procesado ) = $reclamoaux->existeReclamo(); 	
		# if ( $v_procesado )
			# { $estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;}
		
		#==== Factura
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','factura_' . $x_comprobantes);
		$tag->setproperty('clasecss',$estiloComp);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'t_comp'} . '.' 
								. $arreglocomprobantes->[$x_comprobantes]{'n_comp'});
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
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'desc_proveedor'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'fecha_emis'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		
		my $facturaaux		= Tango::Factura->new( $conexionbd->conexion());
		$facturaaux->setProperty('T_COMP'		, $arreglocomprobantes->[$x_comprobantes]{'t_comp'});
		$facturaaux->setProperty('N_COMP'		, $arreglocomprobantes->[$x_comprobantes]{'n_comp'});
		$facturaaux->setProperty('COD_PROVEE'	, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		$facturaaux->setProperty('id_sucursal'	, $arreglocomprobantes->[$x_comprobantes]{'id_sucursal'});
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$facturaaux->getBotonera('', $permisos));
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
	
	my $t_comp	= shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();

	my $queryst="";
	
	$queryst.="SELECT ";
	$queryst.="  isa_recibos_tango.T_COMP, ";
	$queryst.="  isa_recibos_tango.N_COMP, ";
	$queryst.="  isa_recibos_tango.UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_recibos_tango.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="  isa_recibos_tango.COD_CLIENT, ";
	$queryst.="  isa_clientes_tango.desc_cliente ";
	$queryst.=" FROM ";
	$queryst.="  isa_recibos_tango, ";
	$queryst.="  isa_clientes_tango ";
	$queryst.=" WHERE  T_COMP	 =  '" . $t_comp . "' " ;
	###$queryst.="   AND LEYENDA	 != ''";
	$queryst.="   AND isa_recibos_tango.COD_CLIENT = isa_clientes_tango.COD_CLIENT";
	
	if ($forminput->getfield('nro') ne "")
		{
			$queryst.="  AND isa_recibos_tango.N_COMP= '" . $forminput->getfield('nro') . "' ";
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
		my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion());
		$obj_recibo->setProperty('T_COMP'	,$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
		$obj_recibo->setProperty('N_COMP'	,$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
		$obj_recibo->setEstado();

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
	

sub showOC {

	my $pantalla="";

	my $obj_oc	= Tango::OC->new($conexionbd->conexion(),$nro_input);
			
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
			
	$camposform->{'nro'}	= $obj_oc->getProperty('N_ORDEN_CO');
	$camposform->{'fecha'}	= $obj_oc->getProperty('FEC_EMISIO');

    	my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion());					
	$proveedor_aux->getDatosFromCod($obj_oc->getProperty('COD_PROVEE'));
	
	$camposform->{'proveedor'}	= $proveedor_aux->getProperty('descripcion');
	$camposform->{'tabla'}	= $obj_oc->getTablaItems($tipo_input);
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}

sub showPL {

	my $pantalla="";

    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showPL <br>');
	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultapl);
	$tempform->setheaderhtml(0);

	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	if ($tipo_input eq "popup")
		{
			$camposform->{'botonera_pl'} = '';
			$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
		}
	else
		{
			$camposform->{'botonera_pl'} = $obj_pl->getBotoneraPreLiquidacion('GRANDE');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');
		}

	$camposform->{'id_preliquidacion'}	    	= $obj_pl->getProperty('id_preliquidacion');
	$camposform->{'fecha_preliquidacion'}		= $obj_pl->getProperty('fecha_preliquidacion');
    $camposform->{'id_operacion'}	        	= $obj_pl->getProperty('nro_ext_operacion');
    $camposform->{'desc_cliente'}	        	= $obj_pl->getProperty('desc_cliente');
    
    $camposform->{'tabla'}	= $obj_pl->getDatosComprobantesPreliquidacion()
    	                        . "<br><br>"
    	                        . $obj_pl->getDatosComprobantesIsa();
		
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
sub showLineaOC {

	my $pantalla="";

    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en showLineOC <br>');
    $Std::Config::debugging_digikol->ShowOnDebug('  Parametros OC ' . $nro_input. ' Linea ' . $linea_input . ' <br>');
	my $obj_oc		= Tango::OC->new($conexionbd->conexion(),$nro_input);

	my $linea_oc	= $obj_oc->GetDatosLineaOC($linea_input);

    $Std::Config::debugging_digikol->ShowOnDebug('Cargué linea <br>' . $obj_oc->getProperty('COD_PROVEE'));
    
    my $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion());
	$proveedor_aux->getDatosFromCod($obj_oc->getProperty('COD_PROVEE'));

	my $obj_articulo = Ope::Articulo->new($conexionbd->conexion());
	$obj_articulo->getDatosArticuloFromTango($linea_oc->{'COD_ARTICU'});
			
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
		  $linktag->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=OC&nro=" . $linea_oc->{'N_ORDEN_CO'});
		  $linktag->setproperty('content',$tagimgview->gethtml());
		  my $atributos=undef;
		  $linktag->setproperty('atributos',$atributos);

		  $content = $linea_oc->{'N_ORDEN_CO'} . " " .$linktag->gethtml();					
	  	}
	else
	    {$content = $linea_oc->{'N_ORDEN_CO'};}	
	       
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
	
	
	$camposform->{'tabla'}	= $obj_oc->getTablaFacturas($linea_input, $tipo_input);
		
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();

	return $pantalla;
}


sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('FAC','Facturas');
	##$combotipo->addopcion('NC','Notas de Crédito');
	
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
