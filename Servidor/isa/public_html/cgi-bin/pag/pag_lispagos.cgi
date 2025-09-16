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
my $f_today = '2020-01-11';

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
			
			
			$tempform->setruta($Pag::Config::formlispagos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $condic = "";
			
			my $suc_x_defecto = $usuario->getSucursalUsuario();
			
			if ( $suc_x_defecto eq 10)
				{ $condic = ' AND id_sucursal = 10 ';}
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
										$forminput->getfield('id_sucursal')); 
		
			my $v_sucursal	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales WHERE 1=1 ' . $condic , 'id_sucursal' , 
																						'nombre_sucursal', $forminput->getfield('id_sucursal')
																						,'','', 'Y');
			$camposform->{'id_sucursal'}= $v_sucursal->gethtml('N');				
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

					

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Buscar ');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgilispagos . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
		
			my $tempform = Std::Template->new();
			
			
			$tempform->setruta($Pag::Config::formlispagos_op);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $l_comprobante 	= $forminput->getfield('proveedor');
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_nro			= $forminput->getfield('nro');
			
			my $campoaux1 = Std::HTMLObject->new();	
			$campoaux1->setproperty('tipo','hidden');
			$campoaux1->setproperty('name','nro_op');
			$campoaux1->setproperty('value', $l_nro);
			my $atributos=undef;
			$campoaux1->setproperty('atributos',$atributos);		
			
			$Std::Config::debugging_digikol->ShowOnDebug('l_sucursal : ' . $forminput->getfield('id_sucursal') . ' <br>');
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
			
			my $queryst="";
			$queryst.=" SELECT i.T_COMP, i.N_COMP, i.FECHA_EMIS, i.COD_PROVEE, CONVERT(date, i.FECHA_INGRESO) as FECHA_INGRESO, p.NOM_PROVEE ";

			$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . 
							"CPA04 i, "  .
							$sucursal_aux->getProperty('dblink') .  "CPA01 p";
			$queryst.=" WHERE i.T_COMP		= 'O/P' ";
			$queryst.=" AND i.N_COMP		like '%" . $l_nro . "'  " ;
			$queryst.=" AND i.COD_PROVEE	= p.COD_PROVEE  " ;
			$queryst.="  ORDER BY i.N_COMP, i.COD_PROVEE";

			$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
			my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
			my $query_rec 			= $querycomprobantes->queryrecord($queryst);
			
			$camposform->{'txt_errores'} 	= "";

			$camposform->{'comprobante'} 	= 'O/P ' . $forminput->getfield('nro');
			### Seteo imagen para el boton de Ayuda de Buques
			### Seteo imagen para el boton Ver o Consultar
			my $tagimgview	= Std::HTMLObject->new();
			$tagimgview->setproperty('tipo','img');
			$tagimgview->setproperty('name','img_view');
			$tagimgview->setproperty('alt','Ver O/P');
	
			### Seteo imagen para el boton Ver Inhabilitado
			my $tagimgviewinhab 	= Std::HTMLObject->new();
			$tagimgviewinhab->setproperty('tipo','img');
			$tagimgviewinhab->setproperty('name','img_view');
			$tagimgviewinhab->setproperty('alt','Consultar O/P por Tango');

			# Armo celda de Visualizacion
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			my $arch ="";
			####$query_rec->{'N_COMP'} =~ s/^\s+//;
			my $comp =  $query_rec->{'N_COMP'};
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA_INGRESO : ' . $query_rec->{'FECHA_INGRESO'} . ' <br>');
			my $fecha_ingreso = Std::Fecha->new($query_rec->{'FECHA_INGRESO'}, '%Y-%m-%d' );
			my $f_ingr = ymd($fecha_ingreso->getAnio, $fecha_ingreso->getMes,$fecha_ingreso->getDia);
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA_INGRESO : ' . $f_ingr . ' <br>');
			
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA_HOY : ' . $f_today . ' <br>');
			
			$Std::Config::debugging_digikol->ShowOnDebug('N_COMP : x' . $comp . ' <br>');
			 if ( $f_ingr < $f_today)
			 {
					$comp = substr( $comp,2, 12);
			 }else {
					$comp = substr( $comp, 1, 13);
			}		
			$Std::Config::debugging_digikol->ShowOnDebug('N_COMP : x' . $comp . ' <br>');
	
			if (  $l_sucursal eq 1 )
			{
				$arch = $Pag::Config::dirimagenes_pag_ar . "/OP_ " . $comp .  
																"_" . $query_rec->{'COD_PROVEE'} . "." . $Pag::Config::ext_img ;
			}elsif 	(  $l_sucursal eq 2)
			{
				$arch = $Pag::Config::dirimagenes_pag_uk . "/OP_ " . $comp .  
																"_" . $query_rec->{'COD_PROVEE'} . "." . $Pag::Config::ext_img ;
			
			}elsif 	(  $l_sucursal eq 7)
			{
				$arch = $Pag::Config::dirimagenes_pag_nav .  "/OP_ " . $comp . 
																"_" . $query_rec->{'COD_PROVEE'} . "." . $Pag::Config::ext_img ;
			
			}elsif 	(  $l_sucursal eq 10)
			{
				$arch = $Pag::Config::dirimagenes_pag_ush .  "/OP_ " . $comp . 
																"_" . $query_rec->{'COD_PROVEE'} . "." . $Pag::Config::ext_img ;
			
			}
			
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


			unless (-e $arch) {
				(my $arch_t = $arch) =~ s/\.pdf$/_T.pdf/;
				(my $arch_e = $arch) =~ s/\.pdf$/_E.pdf/;
				if (-e $arch_t) {
					$arch = $arch_t;

					$linktag->setproperty('href',  $arch) ;

					$tag->setproperty('content', $linktag->gethtml());
				}
				elsif (-e $arch_e) {
					$arch = $arch_e;

					$linktag->setproperty('href',  $arch) ;

					$tag->setproperty('content', $linktag->gethtml());
				}
				else {
					$tag->setproperty('content', $tagimgviewinhab->gethtml());
				}
			}
			else {

				$linktag->setproperty('href',  $arch) ;

				$tag->setproperty('content', $linktag->gethtml());
			}

			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$camposform->{'img_op'}=$tag->gethtml();
			
			$camposform->{'proveedor'} 		=  $query_rec->{'NOM_PROVEE'} . "(" . $query_rec->{'COD_PROVEE'} . ") ";
			$camposform->{'tabla'}			= &listoComprobantes($l_comprobante, $l_sucursal, $l_nro);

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
		
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Descargar imágenes');
			$camposform->{'boton'} 	= $campoaux->gethtml() . "  " . $b_volver . "  " . $campoaux1->gethtml() . " " . $campoaux2->gethtml() . " " . $campoaux3->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgilispagos . "?action=descargar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();		
			
		}
	elsif ($action eq "descargar")
		{			
			
			my $nro_op		 	= $forminput->getfield('nro_op'); 
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
	
	
		   (my $arreglocomprobantes, my $cantcomprobantes) = &getComprobantesdeOP($l_sucursal, $nro_op);
		   
		   $nro_op = $arreglocomprobantes->[0]{'comp_OP'};
		   
			my $queryst="";
			$queryst.=" SELECT i.T_COMP, i.N_COMP, i.FECHA_EMIS, i.COD_PROVEE, CONVERT(date, i.FECHA_INGRESO) as FECHA_INGRESO, p.NOM_PROVEE ";
			$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . 
							"CPA04 i, "  . 
							$sucursal_aux->getProperty('dblink') .  "CPA01 p";
			$queryst.=" WHERE i.T_COMP		= 'O/P' ";
			$queryst.=" AND i.N_COMP		like '%" . $nro_op . "'  " ;
			$queryst.=" AND i.COD_PROVEE	= p.COD_PROVEE  " ;
			$queryst.="  ORDER BY i.N_COMP, i.COD_PROVEE";

			$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
			my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
			my $query_rec 			= $querycomprobantes->queryrecord($queryst);
			$nro_op =~ s/\s//g;
			my $subdir = "";
			my $path_ori_op = $Pag::Config::dirimagenes_pag_ar;
			
		
			if ( $l_sucursal eq 7)
			{
				$subdir = '/nav';
				$path_ori_op = $Pag::Config::dirimagenes_pag_nav;
			} elsif ( $l_sucursal eq 10 )
			{
				$subdir = '/ush';
				$path_ori_op = $Pag::Config::dirimagenes_pag_ush;
			}
			my $path = $Std::Config::unidad_disco .  '/Servidor/isa/public_html/img_pagos' . $subdir . "/" . $nro_op;
					
			my $error;
			mkdir $path or $error = $!;
			unless (-d $path) {
				die "Cannot create directory '$path': $error";
			}
			my $arch_destino 	= "";
			my $arch_origen 	= "";
			 $Std::Config::debugging_digikol->ShowOnDebug('PATH :' . $path . ' <br>'); 
			my $prestadoraux = Ope::Prestador->new($conexionbd->conexion());			

			my $factant 	= "";
			my $t_comp		= "";
			my $n_comp		= "";
			my $cod_provee	= "";
			my $op_comp		= "";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('OP xxxx:' .$arreglocomprobantes->[0]{'comp_OP'} . 'xxx <br>'); 
			 $Std::Config::debugging_digikol->ShowOnDebug('FECHA_INGRESO : ' . $query_rec->{'FECHA_INGRESO'} . ' <br>');
			my $fecha_ingreso = Std::Fecha->new($query_rec->{'FECHA_INGRESO'}, '%Y-%m-%d' );
			my $f_ingr = ymd($fecha_ingreso->getAnio, $fecha_ingreso->getMes,$fecha_ingreso->getDia);
			  if ( $f_ingr < $f_today)
			 {
					$op_comp = substr( $arreglocomprobantes->[0]{'comp_OP'},2, 12);
			 }else {
					$op_comp = substr( $arreglocomprobantes->[0]{'comp_OP'}, 1, 13);
			}		
			$Std::Config::debugging_digikol->ShowOnDebug('N_COMP : x' . $op_comp . ' <br>');
			my $arch = $path_ori_op . "/OP_ " . $op_comp . 

																"_" . $forminput->getfield('proveedor') . "." . $Pag::Config::ext_img ;
																
			my $arch2 = $path . "/OP_ " . $op_comp . "_" . $forminput->getfield('proveedor') . "." . $Pag::Config::ext_img ;
			
			 $Std::Config::debugging_digikol->ShowOnDebug('arch :' . $arch . ' <br>'); 
			  $Std::Config::debugging_digikol->ShowOnDebug('arch2 :' . $arch2 . ' <br>'); 
			
			copy($arch, $arch2) or die "Copy failed: $!";	
			
			for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
			{
		
	    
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
		
				
				my $comp_aux;
				
				if ( $t_comp eq 'FAC' )
				{
					$comp_aux = Tango::Factura->new($conexionbd->conexion(),$l_sucursal, 'FAC', 
													$n_comp,   $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
					##Invoco al objeto factura
				} elsif ( $t_comp eq 'N/C' )
				{
					## Invoco al objeto n/c
					$comp_aux = Tango::NC->new($conexionbd->conexion(),$l_sucursal, 'N/C', $n_comp
														, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
					
				}
		
				if ( $t_comp eq 'FAC' or $t_comp eq 'N/C' )
				{
		
					my $nombre_arch = $comp_aux->getImagen();
					$arch_destino = $path	. '/' . $nombre_arch . '.pdf';
					
					if ( $l_sucursal eq 10) 
					{ 
						$arch_origen = $Std::Config::unidad_disco .'/Servidor/isa/public_html/imagenes/ush'
								. '/' . $nombre_arch . '.pdf';
					}else{			
					
						my $new_path = Ope::Documento->getImgRoute($nombre_arch);
					
						$arch_origen = $Std::Config::unidad_disco .'/Servidor/isa/public_html/imagenes/ar'
									. '/' . $new_path . $nombre_arch . '.pdf';
					}
							
					$Std::Config::debugging_digikol->ShowOnDebug('Origen' . $arch_origen . ' <br>');   
					$Std::Config::debugging_digikol->ShowOnDebug('Destino' . $arch_destino . ' <br>');   				
					copy($arch_origen, $arch_destino) or die "Copy failed: $!";
				}	
				if ($txt_errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al submitir la operación:<br><br>" . $txt_errores;
				
				}
				else
				{
					### Incorporo llamada para mandar mail....
					# my $opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $operacion->getProperty('id_operacion'));
					# $opelistaux->ArmoArchivos();
					
					$pantalla = "Descarga exitosa!!..<br><br>";							
					
				}
		}	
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
    	$mensaje->settitulo('Consulta O/P');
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
