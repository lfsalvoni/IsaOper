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
use Ope::Sucursal;
use Ope::Cliente;
use Ope::Buque;
use Tango::Preliquidacion;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomprobantescli";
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
			
			$tempform->setruta($Ope::Config::formliscomprobantescliente);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
					
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
						 $forminput->getfield('id_sucursal')); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},
					$camposform->{'script_combos'})= 
							$sucursal_aux->armoComboSucursalesClientes(
								 $forminput->getfield('id_sucursal')
								,$forminput->getfield('cliente'),
								'id_sucursal', 'cliente', 'comprobantes',
								$usuario->getProperty('id_usuario'));
					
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
			
            #==== cliente
            #my $v_combo_clientes	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $Tango::Config::tablaclientes , $Tango::Config::campo_cod_cliente , $Tango::Config::campo_desc_cliente, $forminput->getfield('cliente'),'','');
			#$camposform->{'cliente'}= $v_combo_clientes->gethtml('Y');
			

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
			
			$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantesclientes. "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $l_comprobante = $forminput->getfield('tipocomp');
		 	##  Facturas proveedor
			if ( $l_comprobante)
				{$pantalla=&listoComprobantes();}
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
    	$mensaje->settitulo('Busqueda de comprobantes clientes');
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

sub listoComprobantes{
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
	my $clienteaux; 
	
	
	my $queryst="";
	$queryst.=" SELECT id_sucursal, id_operacion,	leyenda,COD_CLIENT,desc_cliente,id_buque, nombre_buque,T_COMP,N_COMP,unidades,";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emision') . " ";
	$queryst.="FROM ComprobantesEmitidos() ";
	$queryst.="WHERE 1=1 ";
    if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0")
		{
			$clienteaux = Ope::Cliente->new( $conexionbd->conexion(), 
											$forminput->getfield('id_sucursal'), 
											$forminput->getfield('cliente'));
			$queryst.="  AND COD_CLIENT = '" . $clienteaux->getProperty('codigo_cliente') . "' ";
		}

	if ($forminput->getfield('nro_operacion') ne "")
		{
			$queryst.="  AND id_operacion = '" . $operacionaux->getProperty('id_operacion') . "' ";
		}
	if ($forminput->getfield('tipocomp') ne "")
		{
			$queryst.="  AND T_COMP = '" . $forminput->getfield('tipocomp') . "' ";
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

	$queryst.=" ORDER BY fecha_emis";
	 $Std::Config::debugging_digikol->ShowOnDebug('Consulta: ' . $queryst . '<br>');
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
	$tag->setproperty('content','Nro.Comprobante');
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
	$tag->setproperty('content','Fecha.Emisión');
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

	$listado_html .= "</tr>\n";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {

	    # Agrego esta linea para poder tener el dato de la operacion
		if ( !$forminput->getfield('nro_operacion')){
			$operacionaux	= Ope::Operacion->new($conexionbd->conexion(),$arreglocomprobantes->[$x_comprobantes]{'id_operacion'});
		}	
		my $operacion_completa = $operacionaux->getProperty('nro_ext_operacion') . " - " . $arreglocomprobantes->[$x_comprobantes]{'nombre_buque'};
        ####

	    $listado_html .= "<tr>\n";
	    
		#==== Comp
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comp_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '.' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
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
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'desc_cliente'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'fecha_emision'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'unidades'});
		my $content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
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

sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	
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

1;
