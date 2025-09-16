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
use Std::HTMLObject;
use Pag::Config;
use File::Copy;
use Date::Simple('date','today','ymd');
use Cmp::Comprobantes;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lispagos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $id_sucursal_input	= $param->getparam("id_sucursal");

if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
 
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
			
			
			$tempform->setruta($Pag::Config::formlispagoscmp);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
										$forminput->getfield('id_sucursal')); 
		

			my $comprobante_aux = Cmp::Comprobantes->new($conexionbd->conexion()); 

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},
				$camposform->{'script_combos'}, $varonload)= $sucursal_aux->armoComboSucursalesProveedores(
															 $forminput->getfield('id_sucursal')
															,$forminput->getfield('proveedor'),
															'id_sucursal', 'proveedor', 
															'filtrospagos', 
															$usuario->getProperty('id_usuario'));

					

			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'t_comp'}	= $v_combo_comprobantes->gethtml();
			
			#==== Nro de  comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='14';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Buscar ');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgilispagoscmp . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
		
			my $tempform = Std::Template->new();
			
			
			$tempform->setruta($Pag::Config::formlispagos_fac);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $l_proveedor 	= $forminput->getfield('proveedor');
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_nro			= $forminput->getfield('nro');
			
			my $campoaux1 = Std::HTMLObject->new();	
			$campoaux1->setproperty('tipo','hidden');
			$campoaux1->setproperty('name','nro');
			$campoaux1->setproperty('value', $l_nro);
			my $atributos=undef;
			$campoaux1->setproperty('atributos',$atributos);		
			
			$Std::Config::debugging_digikol->ShowOnDebug('l_sucursal : ' . $forminput->getfield('id_sucursal') . ' <br>');
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
			my $fechaaux	= Std::Fecha->new();

			my $queryst="";
			$queryst.=" SELECT i.T_COMP, i.N_COMP, ".$fechaaux->getSqlServerSelect('i.fecha_emis', 'fecha_emis') .", i.COD_PROVEE, CONVERT(date, i.FECHA_INGRESO) as FECHA_INGRESO, p.NOM_PROVEE, i.estado ";

			$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . 
							"CPA04 i
							LEFT JOIN "  .$sucursal_aux->getProperty('dblink') .  "CPA01 p on i.COD_PROVEE	= p.COD_PROVEE ";
			$queryst.=" WHERE i.T_COMP		= 'FAC' ";
			$queryst.=" AND i.N_COMP		= '" . $l_nro . "'  " ;
			$queryst.=" AND p.id_cpa01	= '" . $l_proveedor . "'  " ;
			$queryst.="  ORDER BY i.N_COMP, i.COD_PROVEE";

			$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
			my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
			my $query_rec 			= $querycomprobantes->queryrecord($queryst);
			
			$camposform->{'txt_errores'} 	= "";

			$camposform->{'proveedor'} 		=  $query_rec->{'NOM_PROVEE'} . "(" . $query_rec->{'COD_PROVEE'} . ") ";
			$camposform->{'tabla'}			= &listoComprobantes($query_rec->{'COD_PROVEE'}, $l_sucursal, $l_nro);

			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";
			
			my $campoaux2 = Std::HTMLObject->new();	
			$campoaux2->setproperty('tipo','hidden');
			$campoaux2->setproperty('name','proveedor');
			$campoaux2->setproperty('value',$query_rec->{'COD_PROVEE'});
			my $atributos=undef;
			$campoaux2->setproperty('atributos',$atributos);	
			
			my $campoaux3 = Std::HTMLObject->new();	
			$campoaux3->setproperty('tipo','hidden');
			$campoaux3->setproperty('name','id_sucursal');
			$campoaux3->setproperty('value',$l_sucursal);
			my $atributos=undef;
			$campoaux3->setproperty('atributos',$atributos);	
		
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";

			$camposform->{'boton'} 	=  $b_volver;


			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= '';
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();		
			
		}
	else
		{ $pantalla = "Acción Inválida";}
		

	if ($forminput->getfield('salida') eq 'EX') {
	    print $pantalla ;

	} else {
        #===== ARMO PANTALLA

    	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    if ($tipo_input eq "popup")
    		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Consulta por factura');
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

sub getComprobantesdeFac 
{
	my $l_sucursal	= shift;
	my $l_nro		= shift;
	my $l_proveedor	= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
	my $queryst="";
	
	my $fechaaux	= Std::Fecha->new();

	$queryst 	.=" SELECT  b.T_COMP, b.N_COMP,  b.COD_PROVEE, i.T_COMP_CAN, i.IMPORT_CAN, b.unidades, N_COMP_CAN as comp_OP,  ".$fechaaux->getSqlServerSelect('c.fecha_emis', 'fecha_emis') .",  ".$fechaaux->getSqlServerSelect('b.fecha_emis', 'fecha_emis_fac') .", c.cod_clasif, c.estado,b.estado as estado_fac ";
	$queryst	.=" FROM  " . $sucursal_aux->getProperty('dblink') . "CPA04 b  ";
	$queryst	.=" left JOIN " . $sucursal_aux->getProperty('dblink') . "CPA05 i on i.N_COMP_FAC = b.n_comp and i.COD_PROVEE = b.cod_provee and i.T_COMP_FAC = b.t_comp  AND i.T_COMP_CAN = 'O/P' ";
	$queryst	.=" left JOIN " . $sucursal_aux->getProperty('dblink') . "CPA04 c on i.N_COMP_CAN = c.n_comp and i.COD_PROVEE = c.cod_provee and i.T_COMP_CAN = c.t_comp ";
	$queryst	.=" WHERE b.T_COMP = 'FAC' AND b.N_COMP  = '" . $l_nro . "' COLLATE Modern_Spanish_CI_AS  AND b.COD_PROVEE = '".$l_proveedor."'	";
	$queryst	.="  ORDER BY b.fecha_emis";

	$Std::Config::debugging_digikol->ShowOnDebug('Query comprobantes desde fac: ' . $queryst . ' <br>');
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes		= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();
	
	
	return ($arreglocomprobantes, $cantcomprobantes);

}
 
sub listoComprobantes {
	
	my $l_proveedor		= shift;
	my $l_sucursal		= shift;
	my $l_nro			= shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();
	my $operacion_aux= Ope::Operacion->new($conexionbd->conexion());
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Sucursal: ' . $l_sucursal 	. ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Nro op: ' 	. $l_nro 		. ' <br>');
	
	(my $arreglocomprobantes, my $cantcomprobantes) = &getComprobantesdeFac($l_sucursal, $l_nro, $l_proveedor);
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Cantcomprobantes: ' 	. $cantcomprobantes 		. ' <br>');
    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de Recibo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_oco');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro de factura');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna fecha emis
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emis');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha de emisi&oacute;n');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna importe 
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Nro. de Recibo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_oco');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro de O/P');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	##my $tag = Std::HTMLObject->new();	
	##$tag->setproperty('tipo','celda');
	##$tag->setproperty('name','tit_buque');
	##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	##$tag->setproperty('content','Buque');
	##my $atributos=undef;
	##$tag->setproperty('atributos',$atributos);
	##$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna fecha emis
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emis');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha de emisi&oacute;n');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna estado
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

    $listado_html 	.= "</tr>\n";
	my $factant 	= "";
	my $t_comp		= "";
	my $n_comp		= "";
	my $cod_provee	= "";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
		$listado_html .= "<tr>\n";
	    

		my $comp_aux = Tango::Factura->new($conexionbd->conexion(),$l_sucursal, 'FAC', 
												$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},   $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		
		my $nombre_arch = $comp_aux->getImagen();
		
		my $new_path = Ope::Documento->getImgRoute($nombre_arch);
		my $arch = $Cmp::Config::dirimagenes_ar . "/" . $new_path . $nombre_arch. "." . $Cmp::Config::ext_img;
		
		my $img;
		my $title;
		my $href;
		my $link;
		
		unless (-e $arch){
			$img = $Std::Theme::botonfacturaasociadaOCinhab;
			$title = "Consultar Factura por Tango";
		}else {
			$img = $Std::Theme::botonfacturaasociadaOC;
			$title = "Ver Factura";
			$link.="<a href='" . $arch   . "' target='_blank'>";
		}

		$link.="<img src='" . 
											$img . "' height=\"25\" border=\"0\" alt='".$title."'></a>";
			
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . "." .$arreglocomprobantes->[$x_comprobantes]{'N_COMP'}." - ".$link);
		my $atributos=undef; 
		$atributos->{'width'}='200';		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'fecha_emis_fac'});
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'unidades'});
		my $monto=$numero->FormatoNumero('MONEDA',3);
		
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $monto);
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'estado_fac'});
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$t_comp 	= 'O/P';
		$n_comp 	= $arreglocomprobantes->[$x_comprobantes]{'comp_OP'};
		
		if ($n_comp){
		
			#==== Detalle de la Columna Nro
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$t_comp . "." .$n_comp);
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'fecha_emis'});
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'estado'});
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			my $arch;
			
			if (  $l_sucursal eq 1 )
			{
				$arch = $Pag::Config::dirimagenes_pag_ar . "/OP_" . $n_comp .  
																"_" . $l_proveedor . "." . $Pag::Config::ext_img ;
			}elsif 	(  $l_sucursal eq 2)
			{
				$arch = $Pag::Config::dirimagenes_pag_uk . "/OP_" . $n_comp .  
																"_" . $l_proveedor . "." . $Pag::Config::ext_img ;
			
			}elsif 	(  $l_sucursal eq 7)
			{
				$arch = $Pag::Config::dirimagenes_pag_nav .  "/OP_" . $n_comp . 
																"_" . $l_proveedor . "." . $Pag::Config::ext_img ;
			
			}
			
			unless (-e $arch) {
				(my $arch_t = $arch) =~ s/\.pdf$/_T.pdf/;
				(my $arch_e = $arch) =~ s/\.pdf$/_E.pdf/;
				if (-e $arch_t) {
					$arch = $arch_t;
				}
				elsif (-e $arch_e) {
					$arch = $arch_e;
				}
			}
			

			my $tagimgview	= Std::HTMLObject->new();
			$tagimgview->setproperty('tipo','img');
			$tagimgview->setproperty('name','img_view');
			$tagimgview->setproperty('alt','Ver O/P');
			
			### Seteo imagen para el boton Ver Inhabilitado
			my $tagimgviewinhab 	= Std::HTMLObject->new();
			$tagimgviewinhab->setproperty('tipo','img');
			$tagimgviewinhab->setproperty('name','img_view');
			$tagimgviewinhab->setproperty('alt','Consultar O/P por Tango');
				
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
				
			$linktag->setproperty('href',  $arch) ;
			
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
			my $atributos=undef;
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgview->setproperty('atributos',$atributos);
			$tagimgviewinhab->setproperty('atributos',$atributos);
			
			$linktag->setproperty('content',$tagimgview->gethtml());
			my $atributos=undef;
			$atributos->{'target'}='_blank';
			$linktag->setproperty('atributos',$atributos);
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','view');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			unless (-e $arch) 
			{
				$tag->setproperty('content',$tagimgviewinhab->gethtml());
			}else {
				$tag->setproperty('content',$linktag->gethtml());
			}
			$listado_html.=$tag->gethtml();
		}else{

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',"No tiene O/P asociada");
			my $atributos=undef; 
			$atributos->{'colspan'}='5';		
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

sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp','FAC'); 

	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('FAC','Facturas');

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

1;
