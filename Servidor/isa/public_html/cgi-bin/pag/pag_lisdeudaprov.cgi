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
use Tango::Factura;
use Tango::NC;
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
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Std::HTMLObject;
use Pag::Config;
use File::Copy;
use Number::Format;


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisdeudaprov";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");

if (!($action))
	{$action = "filtros";}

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

	if ($action eq "filtros")
	{
			my $tempform = Std::Template->new();
			
			
			$tempform->setruta($Pag::Config::formlisdeuda1);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			#==== Combo sucursal
			# my $v_combo_sucursal		= &armocombosucursal($usuario->getSucursalUsuario());			
			# $camposform->{'id_sucursal'}    		= $v_combo_sucursal->gethtml();
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal')); 
			#==== Campo sucursal
			($camposform->{'id_sucursal'},$camposform->{'tipo_provee'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalTipoProvee($forminput->getfield('id_sucursal'),
										$forminput->getfield('tipo_provee'),
										'id_sucursal', 
										'tipo_provee', 
										'filtrosdeuda',
										$usuario->getProperty('id_usuario'));
			
			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_referencia');
			$campoaux->setproperty('value',$forminput->getfield('fecha_referencia'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_referencia'}	= $campoaux->gethtml();
			
			my $v_reclamo	= &armoComboFiltroProvee();
			$camposform->{'cb_reclamo'}= $v_reclamo->gethtml('Y');
			
			# #==== Proveedor
            # my $v_combo_tipo_proveedores = Std::ComboTabla->new($conexionbd->conexion(),'tipo_provee', $Tango::Config::tablatipo_provee , 
											# $Tango::Config::campo_cod_rubro , 
											# $Tango::Config::campo_desc_rubro, $forminput->getfield('tipo_provee'),'','');
			# $camposform->{'tipo_provee'} = $v_combo_tipo_proveedores->gethtml('Y');
			
			$camposform->{'titulo_adm'}		= "Excluir Adm. y Exclusiones: ";
					
			#==== Generar checkbox
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','cb_adm');
			$campoaux->setproperty('value','N');
			my $atributos=undef;
			$campoaux->setproperty('checked',0);
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'cb_adm'}	= $campoaux->gethtml();

			
			my $v_salida	= &armocombosalida('cb_salida');
			$camposform->{'cb_salida'}= $v_salida->gethtml();
					

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Consultar Deuda ');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgilisdeudaprov . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $validaciones="";
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_fecha			= $forminput->getfield('fecha_referencia');
			my $l_cb_reclamo	= $forminput->getfield('cb_reclamo');
			my $l_salida		= $forminput->getfield('cb_salida');
			my $l_cb_adm		= $forminput->getfield('cb_adm');
			my $l_tipo_provee	= $forminput->getfield('tipo_provee');
			
			my $v_fecha = 'getdate()';
			if ( $l_fecha )
			{
				my $fechaaux= Std::Fecha->new($l_fecha);
				$v_fecha = "'" . $fechaaux->getFecha('DB') . "'";
				
			}	
			my $queryst="";
			$queryst.=" SELECT ";
			if ( !$l_cb_reclamo or  $l_cb_reclamo eq 'SINRECL')
			{
				$queryst.=" COD_PROVEE, NOM_PROVEE, FECHA_INHA, SUM(Menor30d) as Menor30d, SUM(Entre30y45) as Entre30y45, 
									SUM(Entre46y60) as Entre46y60, SUM(Entre61y90) as Entre61y90, SUM(Mayor90) as Mayor90 ";
			}  else 
			{
				$queryst.=" * ";
			}
			if ($l_sucursal == '7')
			{
				$queryst.=" FROM dbo.DeudaProveedoresNAVI( " . $v_fecha . ") ";
			}else{
				$queryst.=" FROM dbo.DeudaProveedoresISA( " . $v_fecha . ") ";
			}	
			$queryst.=" WHERE 1=1 ";
			
			if ( $l_cb_reclamo eq 'SINRECL') 
					{$queryst.=" AND Estado_Aut <> 'R' ";}
			elsif ( $l_cb_reclamo eq 'CONRECL')		
				{$queryst.=" AND  Estado_Aut = 'R' "; }
				
			if ($l_cb_adm  ne "") {
			 $queryst.="  AND COD_RUBRO not in ('01', '04') "; #### codigo de proveedores administrativos y exclusiones
			}
			if ($l_tipo_provee  ne "" && !$l_cb_adm) {
				$queryst.="  AND COD_RUBRO = '" . $l_tipo_provee   . "' ";
			}
			
			if (  $l_cb_reclamo ne 'CONRECL' or !$l_cb_reclamo)
				{$queryst.=" GROUP BY  COD_PROVEE, NOM_PROVEE, FECHA_INHA ";}
				
			$queryst.="  ORDER BY NOM_PROVEE ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
			my $queryprovee	= Std::Query->new($conexionbd->conexion());
			$queryprovee->querymultiple($queryst);
			my $arregloproveedores		= $queryprovee->getfilas();		   
			my $cantproveedores			= $queryprovee->getcantfilas();
		
			( my $cantcomprobantes, my $resultado ) = &listoDeudaProveedores($arregloproveedores, $cantproveedores, $l_salida, $l_fecha);
			if ( $cantcomprobantes eq 0 )
			{
					$pantalla = $resultado;
			} elsif ( $l_salida eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

			}else{
				my $tempform = Std::Template->new();
				$tempform->setruta($Pag::Config::formlisdeuda2);
				$tempform->setheaderhtml(0);
		
				my $camposform;
				$camposform->{'txt_errores'} 	= "";
				my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
				if ( !$l_fecha)
					{ $l_fecha = $obj_fecha->getFecha('DB');}
				$camposform->{'fecha'}			= $l_fecha;
				$camposform->{'tabla'}			= $resultado;

				my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";
			
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Volver');
				$camposform->{'boton'} 	=  $b_volver ;

				my $campoaux = Std::HTMLObject->new();
				$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}	
			
		}
	else
		{ $pantalla = "Acción Inválida";}
		
    #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	if ($tipo_input eq "popup")
		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
	$mensaje->setusuario($usuario);
    $mensaje->settitulo('Deuda de Proveedores');
	$mensaje->setonload($varonload);
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
   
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

sub getComprobantesdeOP 
{
	my $l_sucursal	= shift;
	my $l_nro		= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
	my $queryst="";
	
	
	$queryst 	.=" SELECT i.T_COMP_FAC, i.N_COMP_FAC, i.COD_PROVEE, i.T_COMP_CAN, i.N_COMP_CAN, i.IMPORT_CAN, facts.comp_OP ";
	$queryst	.=" FROM " . $sucursal_aux->getProperty('dblink') . "CPA05 i, ";
	$queryst	.=" 	(SELECT T_COMP_FAC, N_COMP_FAC, COD_PROVEE, N_COMP_CAN as comp_OP
							FROM " . $sucursal_aux->getProperty('dblink') . "CPA05 
							WHERE T_COMP_CAN = 'O/P' AND N_COMP_CAN  like '%" . $l_nro . "' 
						) as facts";
	$queryst	.=" WHERE i.T_COMP_FAC	= facts.T_COMP_FAC ";
	$queryst	.=" AND i.N_COMP_FAC	= facts.N_COMP_FAC ";
	$queryst	.=" AND i.COD_PROVEE	= facts.COD_PROVEE";
	$queryst	.=" AND i.T_COMP_CAN not in ( 'DCG', 'DCP' , 'PRO', 'PRC')";
	$queryst	.="  ORDER BY i.N_COMP_FAC, i.COD_PROVEE";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes		= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();
	
	
	return ($arreglocomprobantes, $cantcomprobantes);

}
 
sub listoComprobantes {
	
	my $l_comprobante	= shift;
	my $l_sucursal		= shift;
	my $l_nro			= shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();
	my $operacion_aux= Ope::Operacion->new($conexionbd->conexion());
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Sucursal: ' . $l_sucursal 	. ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Nro op: ' 	. $l_nro 		. ' <br>');
	
	(my $arreglocomprobantes, my $cantcomprobantes) = &getComprobantesdeOP($l_sucursal, $l_nro);
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Cantcomprobantes: ' 	. $cantcomprobantes 		. ' <br>');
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
	
	#==== Header de la Columna Nro. de operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Operación');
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

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    $listado_html 	.= "</tr>\n";
	my $factant 	= "";
	my $t_comp		= "";
	my $n_comp		= "";
	my $cod_provee	= "";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
		$listado_html .= "<tr>\n";
	    
		if ( $factant ne $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'})
		{
			$t_comp 	= $arreglocomprobantes->[$x_comprobantes]{'T_COMP_FAC'};
			$n_comp 	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'};
			$factant	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'}; 
		} else {
			$t_comp 	= $arreglocomprobantes->[$x_comprobantes]{'T_COMP_CAN'};
			$n_comp 	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_CAN'};
					
		}
		
		$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> T_comp : ' 	.$arreglocomprobantes->[$x_comprobantes]{'T_COMP_FAC'}		. ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> N_comp : ' 	. $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'} 		. ' <br>');
		
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$t_comp . "." .$n_comp);
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $comp_aux;
				
		if ( $t_comp eq 'FAC' )
		{
			$comp_aux = Tango::Factura->new($conexionbd->conexion(), $l_sucursal, 'FAC', 
											$n_comp,   $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
			##Invoco al objeto factura
		} elsif ( $t_comp eq 'N/C' )
		{
			## Invoco al objeto n/c
			$comp_aux = Tango::NC->new($conexionbd->conexion(), $l_sucursal, 'N/C', $n_comp
												, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
			
		}
		
		if ( $t_comp eq 'FAC' or $t_comp eq 'N/C' )
		{
		
		
			$operacion_aux->getIdfromNroExterno($comp_aux->getProperty('COD_CLASIF'));
			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $operacion_aux->getProperty('id_buque'));
			
			#==== Detalle de la Columna Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','operacion_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$operacion_aux->getProperty('nro_ext_operacion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$buque_aux->getProperty('nombre'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$comp_aux->getBotonera('', $permisos, $id_programa));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
		} 	

		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;
}


sub listoDeudaProveedores {
	
	my $arregloproveedores	= shift;
	my $cantproveedores		= shift;
	my $l_salida			= shift;
	my $l_fecha				= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	$Std::Config::debugging_digikol->ShowOnDebug('listoDeudaProveedores --> Cantproveedores: ' 	. $cantproveedores 		. ' <br>');
    my $listado_html	="";
	
	
	if ( $l_salida eq 'PT')
	{
		
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";

		#==== Header de la Columna Nro. de Recibo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Razón Social');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna < 30 días
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_menor_30');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','<30 días');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna 30d - 45 d
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_30a45d');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Entre 30 y 45');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna 46 d a 60 d
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_46a60d');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Entre 46 y 60');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna 61 a 90 d
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_61da90d');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Entre 61 y 90');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna > 90
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_mayor90d');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','>90 días');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Total USDs
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tot_usds');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total U$S');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html 	.= "</tr>\n";
		
	}	
	my $totalxprovee 	= 0.00;
	my $totalmenos30 	= 0.00;
	my $totale30a45 	= 0.00;
	my $totale46a60 	= 0.00;
	my $totale61a90 	= 0.00;
	my $totalmayor90 	= 0.00;
	my $sumtotalxprovee	= 0.00;
	my $arreglo_listado;
	my $ind_prov		=0;
	
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantproveedores; $x_comprobantes++)
	{
	
		$totalxprovee =    $arregloproveedores->[$x_comprobantes]{'Menor30d'}   + $arregloproveedores->[$x_comprobantes]{'Entre30y45'}  +
						   $arregloproveedores->[$x_comprobantes]{'Entre46y60'}  +  $arregloproveedores->[$x_comprobantes]{'Entre61y90'} + 
						   $arregloproveedores->[$x_comprobantes]{'Mayor90'};
						   
		$totalmenos30 	+= $arregloproveedores->[$x_comprobantes]{'Menor30d'};
		$totale30a45	+= $arregloproveedores->[$x_comprobantes]{'Entre30y45'};
		$totale46a60 	+= $arregloproveedores->[$x_comprobantes]{'Entre46y60'};
		$totale61a90 	+= $arregloproveedores->[$x_comprobantes]{'Entre61y90'};
		$totalmayor90 	+= $arregloproveedores->[$x_comprobantes]{'Mayor90'};
		$sumtotalxprovee += $totalxprovee;				   
		
						   
		if ( $totalxprovee )
		{	
			
			if ( $l_salida eq 'EX' )
			{
				$arreglo_listado->[$ind_prov]{'COD_PROVEE'} 	= $arregloproveedores->[$x_comprobantes]{'COD_PROVEE'};
				$arreglo_listado->[$ind_prov]{'NOM_PROVEE'} 	= $arregloproveedores->[$x_comprobantes]{'NOM_PROVEE'};
				$arreglo_listado->[$ind_prov]{'FECHA_INHA'}		= $arregloproveedores->[$x_comprobantes]{'FECHA_INHA'};
				$arreglo_listado->[$ind_prov]{'Menor30d'}		= $arregloproveedores->[$x_comprobantes]{'Menor30d'};
				$arreglo_listado->[$ind_prov]{'Entre30y45'}		= $arregloproveedores->[$x_comprobantes]{'Entre30y45'};
				$arreglo_listado->[$ind_prov]{'Entre46y60'}		= $arregloproveedores->[$x_comprobantes]{'Entre46y60'};
				$arreglo_listado->[$ind_prov]{'Entre61y90'}		= $arregloproveedores->[$x_comprobantes]{'Entre61y90'};
				$arreglo_listado->[$ind_prov]{'Mayor90'}		= $arregloproveedores->[$x_comprobantes]{'Mayor90'};
				$arreglo_listado->[$ind_prov]{'totalxprovee'}	= $totalxprovee;
				$ind_prov++;
				
			} else
			{
				my $estilo = "";
				my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
				$listado_html .= "<tr>\n";
	    		my $estilo_prov = $Std::Theme::EstiloCeldaTextoResaltado;
				
				if (  $arregloproveedores->[$x_comprobantes]{'FECHA_INHA'} ne '1800-01-01 00:00:00.000')
					{ $estilo_prov = $Std::Theme::EstiloCeldaTextoRojo1;}
					
				#==== Detalle de la Columna Nro
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nomprovee_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_prov);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'NOM_PROVEE'} . '(' . $arregloproveedores->[$x_comprobantes]{'COD_PROVEE'} . ')' );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				my $content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'Menor30d'});
				if ( $arregloproveedores->[$x_comprobantes]{'Menor30d'} >= 0 )
					{$estilo = $Std::Theme::EstiloCeldaNumero;}
				else 	
					{$estilo = $Std::Theme::EstiloCeldaNumeroRojo1;}
					
				#==== Detalle de la Columna menor 30
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','menor30_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				$content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'Entre30y45'});
				if ( $arregloproveedores->[$x_comprobantes]{'Entre30y45'} >= 0)
					{$estilo = $Std::Theme::EstiloCeldaNumero;}
				else 	
					{$estilo = $Std::Theme::EstiloCeldaNumeroRojo1;}
				#==== Detalle de la Columna entre 30 y 45 días.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','30a45d_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content', $content);
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
				$content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'Entre46y60'});
				if ( $arregloproveedores->[$x_comprobantes]{'Entre46y60'} >= 0)
					{$estilo = $Std::Theme::EstiloCeldaNumero;}
				else 	
					{$estilo = $Std::Theme::EstiloCeldaNumeroRojo1;}
				#==== Detalle de la Columna entre 46 y 60 días 
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','46a60d_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
			
				$content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'Entre61y90'});
				if ( $arregloproveedores->[$x_comprobantes]{'Entre61y90'} >= 0)
					{$estilo = $Std::Theme::EstiloCeldaNumero;}
				else 	
					{$estilo = $Std::Theme::EstiloCeldaNumeroRojo1;}
				#==== Detalle de la Columna entre 61 y 90 días 
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','61a90d_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
			
			
				$content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'Mayor90'});
				if ( $arregloproveedores->[$x_comprobantes]{'Mayor90'} >= 0)
					{$estilo = $Std::Theme::EstiloCeldaNumero;}
				else 	
					{$estilo = $Std::Theme::EstiloCeldaNumeroRojo1;}
				#==== Detalle de la Columna mayor a 90 días 
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','mayora90_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
			
				#==== Detalle de la Columna TOTA U$S
				$content	= $numero->format_number($totalxprovee);
				if ( $totalxprovee >= 0)
					{$estilo = $Std::Theme::EstiloCeldaNumeroResaltado;}
				else 	
					{
						
					$estilo = $Std::Theme::EstiloCeldaNroResaltadoRojo;}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','totaldols_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
				$listado_html .= "</tr>\n";
			}
		
		} 
		
	}	
	
	if ($cantproveedores == 0)
	    {$listado_html = "No hay deuda pendiente en proveedores.";}
    else
	{ 	
	 
		if ( $l_salida  eq 'EX' ) 
		{
			$listado_html = &imprimoListadoDeudaProveedores($arreglo_listado, 
															$ind_prov, 
															$totalmenos30, $totale30a45, $totale46a60, $totale61a90, $totalmayor90, $sumtotalxprovee , $l_fecha);
		}else{	
        
			$listado_html .= "<tr>\n";
			my $estilofoo	= "";
			
			my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
			#==== Detalle de la Columna Nro
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nomprovee_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', 'Total General');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			if ( $totalmenos30 >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}
			
			my $content	= $numero->format_number($totalmenos30);
			#==== Detalle de la Columna menor 30
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','menor30_fin');
			$tag->setproperty('clasecss', $estilofoo);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			if ( $totale30a45 >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}
				
			$content	= $numero->format_number($totale30a45);
			#==== Detalle de la Columna entre 30 y 45 días.
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','30a45d_fin');
			$tag->setproperty('clasecss',$estilofoo);
			$tag->setproperty('content', $content);
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			if ( $totale46a60 >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}
				
			$content	= $numero->format_number($totale46a60);
			#==== Detalle de la Columna entre 46 y 60 días 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','46a60d_fin');
			$tag->setproperty('clasecss',$estilofoo);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
				
			if ( $totale61a90 >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}	
				
			$content	= $numero->format_number($totale61a90);	
			#==== Detalle de la Columna entre 61 y 90 días 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','61a90d_fin');
			$tag->setproperty('clasecss',$estilofoo);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
				
			if ( $totalmayor90 >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}	
				
			$content	= $numero->format_number($totalmayor90);			
			#==== Detalle de la Columna mayor a 90 días 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','mayora90_fin');
			$tag->setproperty('clasecss',$estilofoo);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
				
			if ( $sumtotalxprovee >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}	
				
			$content	= $numero->format_number($sumtotalxprovee);		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','totaldols_fin');
			$tag->setproperty('clasecss',$estilofoo);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			$listado_html .= "</tr>\n";
			$listado_html .= "</table>\n";

		}
	}
	
	return ($cantproveedores, $listado_html) ;
}


sub imprimoListadoDeudaProveedores() 
{
	my $arreglo_listado	= shift;
	my $cantprov 		= shift; 
	my $totalmenos30	= shift;
	my $totale30a45		= shift;
	my $totale46a60		= shift;
	my $totale61a90		= shift;
	my $totalmayor90	= shift;
	my $sumtotalxprovee = shift;
	my $l_fecha			= shift;

   
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "DeudoProveedores_" . $$ . ".xlsx";
	
	open F_LOG, "> ../../log/DeudaProveedores.log ";
	
	# Creo el Archivo Excel  
	   # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();
		
	$worksheet->set_paper(9);
	$worksheet->set_landscape(); 
	$worksheet->fit_to_pages( 1, 0 );
	$worksheet->set_margin_right(0);
	$worksheet->set_margin_left(0);
	##$worksheet->print_area( 'A:N' );
	
		
	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 80);
	$worksheet->set_column(1, 1, 20);
	$worksheet->set_column(2, 2, 20);
	$worksheet->set_column(3, 3, 20);
	$worksheet->set_column(4, 4, 20);
	$worksheet->set_column(5, 5, 20);
	$worksheet->set_column(6, 6, 20);
		
		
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
	$f_price_head->set_num_format('#,##0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head_red = $workbook->add_format();
	$f_price_head_red->set_bold();
	$f_price_head_red->set_size(12);
	$f_price_head_red->set_align('right');
	$f_price_head_red->set_num_format('#,##0.00');
	$f_price_head_red->set_border(2);
	$f_price_head_red->set_border_color('black');
	$f_price_head_red->set_bg_color('silver');
	$f_price_head_red->set_bg_color('red');
		
	# Create a format for the stock price
	my $f_text = $workbook->add_format();
	$f_text->set_size(12);
	$f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format for the stock price
	my $f_text_red = $workbook->add_format();
	$f_text_red->set_size(12);
	$f_text_red->set_align('left');
	$f_text_red->set_border(1);
	$f_text_red->set_color('red');

	# Create a format for the stock price
	my $f_price_red = $workbook->add_format();
	$f_price_red->set_size(12);
	$f_price_red->set_align('right');
	$f_price_red->set_num_format('#,##0.00');
	$f_price_red->set_border(1);
	$f_price_red->set_border_color('black');
	$f_price_red->set_color('red');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	$f_price->set_num_format('#,##0.00');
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
	
	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	if ( !$l_fecha)
		{ $l_fecha = $obj_fecha->getFecha('DB');}
	$worksheet->write($head_line, 0, 'FECHA REFERENCIA: '	, 	$header);
	$worksheet->write($head_line, 1,  $l_fecha	, 	$header);	

	$head_line = $head_line + 3;	
	
	$worksheet->write($head_line, 0, 'PROVEEDOR'	, 	$header);
	$worksheet->write($head_line, 1, '< 30 DIAS'	, 	$f_price_head);
	$worksheet->write($head_line, 2, 'ENTRE 30 y 45',	$f_price_head);
	$worksheet->write($head_line, 3, 'ENTRE 46 y 60',	$f_price_head);
	$worksheet->write($head_line, 4, 'ENTRE 61 y 90', 	$f_price_head);
	$worksheet->write($head_line, 5, '> 90 DIAS', 		$f_price_head);
	$worksheet->write($head_line, 6, 'TOTAL U$S', 		$f_price_head);
			

	my $rec_line = $head_line + 1;	
	my $format_text = ""; 
	my $format_price = "";
	
	for (my $x_operaciones=0; $x_operaciones < $cantprov; $x_operaciones++)
	{
		# Armo Linea
		$Std::Config::debugging_digikol->ShowOnDebug('listoDeudaProveedores --> FECHA PROVEE: ' 	. 
								$arreglo_listado->[$x_operaciones]{'FECHA_INHA'} 		. ' <br>');
		$format_text = 	$f_text;					
		if ( $arreglo_listado->[$x_operaciones]{'FECHA_INHA'} ne '1800-01-01 00:00:00.000')
			{	$format_text = $f_text_red;}
				
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} . '(' . $arreglo_listado->[$x_operaciones]{'COD_PROVEE'} . ')', 	$format_text);
		
		if ( $arreglo_listado->[$x_operaciones]{'Menor30d'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}
		$worksheet->write($rec_line, 1,	$arreglo_listado->[$x_operaciones]{'Menor30d'}, 	$format_price);	
		
		if ( $arreglo_listado->[$x_operaciones]{'Entre30y45'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'Entre30y45'}, 	$format_price);	
			
		if ( $arreglo_listado->[$x_operaciones]{'Entre46y60'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'Entre46y60'},   $format_price);	
			
		if ( $arreglo_listado->[$x_operaciones]{'Entre61y90'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}	
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'Entre61y90'},  	$format_price);	
			
		if ( $arreglo_listado->[$x_operaciones]{'Mayor90'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'Mayor90'},   	$format_price); 
		
		if ( $arreglo_listado->[$x_operaciones]{'totalxprovee'} >= 0 )
			{ $format_price = $f_price;}
		else 	
			{ $format_price = $f_price_red;}
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'totalxprovee'}, $format_price); 
			
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
	$rec_line += 1;
	
	my $format_price_head = "";    
	$worksheet->write($rec_line, 0, 'Total General ' , 	$header);
	if ( $totalmenos30 >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 1,	$totalmenos30, 		$format_price_head);
	
	if ( $totale30a45 >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 2, $totale30a45, 		$format_price_head);
	
	if ( $totale46a60 >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 3,	$totale46a60 ,   	$format_price_head);
	
	
	if ( $totale61a90 >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 4,	$totale61a90,  		$format_price_head);
	
	if ( $totalmayor90 >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 5, $totalmayor90,   	$format_price_head); 
	
	if ( $sumtotalxprovee >= 0 )
		{ $format_price_head = $f_price_head;}
	else 	
		{ $format_price_head = $f_price_head_red;}
	$worksheet->write($rec_line, 6,	$sumtotalxprovee , 	$f_price_head); 	
	
	$rec_line += 1;
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_lisdeudaprov.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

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
	



sub armoComboFiltroProvee {
	my $combotipo= Std::ComboOpciones->new('cb_reclamo',''); 

	$combotipo->addopcion('CONRECL','En Reclamo');
	$combotipo->addopcion('SINRECL','Sin Reclamo');
	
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

sub armocombosucursal() { 
	my $sucur_def = shift;
	
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst ="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_sucursales ";
	if ($sucur_def == '7')
	{
		$queryst.=" WHERE id_sucursal = '7'";
	}else{
		$queryst.=" WHERE id_sucursal IN ('7', '1')";
	}
	
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_sucursal', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_sucursal'}, 
							$arreglooperacion->[$x_operacion]{'nombre_sucursal'} );
	 }

	return $combotipo;
}


1;
