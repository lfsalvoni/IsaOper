#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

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
use Ope::Operacion;
use Ope::Cliente;
use Ope::Prestador;
use Ope::Documento;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;
use Tango::ND;
use Crm::Reclamo;
use Cmp::Comprobantes;
use Cmp::Comprobantes_Web;
use Cmp::Config;

my $conexionbd = Std::BD->conecto(); 


my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="addcomprobantes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_parada_input		= $param->getparam("parada");
my $id_linea_input		= $param->getparam("linea");
my $tipo_comprobante	= $param->getparam("tcomp");
my $n_comp_input		= $param->getparam("ncomp");
my $cod_provee_input	= $param->getparam("cod_provee");
my $tipo_imagen			= $param->getparam("timg");
my $action				= $param->getparam("action");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $selectcomp			= $param->getparam("selectcomp");
my $nro_operacion_input	= $param->getparam("nro_operacion");															

my $query			= "";

if ($action eq 'getComprobanteDataOLD'){

	print "Content-type: text/html\n\n";
	my $cod_barras = $param->getparam("cod_barras");
	
	my $query      = Std::Query->new($conexionbd->conexion());

	my $queryst="
				SELECT empresa_nombre, empresa_base, dir_docum 
					FROM " . $Cmp::Config::tablaempresas  . "  e 
					WHERE id_sucursal = " . $param->getparam("id_sucursal_hidden"). " 
		    ";
	my $query_rec = $query->queryrecord($queryst);
	my $dir_docum 		= $query_rec->{'dir_docum'};
			
	my $new_path = Ope::Documento->getImgRoute($cod_barras);
	my $full_route = $Cmp::Config::dirimagenes  . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;

	if (-e $full_route){
		my $src = $Cmp::Config::urlimagenesweb . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;
		print $src;
	} 
	exit;
}

if ($action eq 'getComprobanteData'){
	use JSON; 

	print "Content-type: text/html\n\n";
	my $cod_barras = $param->getparam("cod_barras");
	
	my $query      = Std::Query->new($conexionbd->conexion());

	my $queryst="
				SELECT empresa_nombre, empresa_base, dir_docum , id_empresa
					FROM " . $Cmp::Config::tablaempresas  . "  e 
					WHERE id_sucursal = " . $param->getparam("id_sucursal_hidden"). " 
		    ";
	my $query_rec = $query->queryrecord($queryst);
	my $dir_docum 		= $query_rec->{'dir_docum'};
	my $id_empresa 		= $query_rec->{'id_empresa'};

	my $queryst_comp ="
				  		Select * FROM isa_comprobantes.dbo.cmp_comprobantes
				  		where 
  						id_empresa = '".$id_empresa."'
  						and id_imagen = '".$cod_barras."' ";
						
	my $query_rec_cmp = $query->queryrecord($queryst_comp);
	my $tipo_comp 		= $query_rec_cmp->{'tipo_comp'};
	my $nro_comp 		= $query_rec_cmp->{'nro_comp'};
	my $fecha_emis 		= $query_rec_cmp->{'fecha_recep'};
	my $new_path = Ope::Documento->getImgRoute($cod_barras);
	
	my $full_route;
	
	if ($param->getparam("id_sucursal_hidden") eq '10'){
		$full_route = $Cmp::Config::dirimagenesweb_ush.'/'.$cod_barras.".".$Cmp::Config::ext_img_web;
	}else{
		$full_route = $Cmp::Config::dirimagenes  . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;
	}
	
	if (-e $full_route){
		my $src;
		if ($param->getparam("id_sucursal_hidden") eq '10'){
			$src = $Cmp::Config::urlimagenesweb.'/ush/'.$cod_barras.".".$Cmp::Config::ext_img_web;
		}else{
			$src = $Cmp::Config::urlimagenesweb . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;
		}
		
		my %response = (
			nro_comp   => $nro_comp,
			t_comp     => $tipo_comp,
			fecha_emis => $fecha_emis,
			img_src    => $src
		);
		print to_json(\%response);
	} 
	exit;
}

if ($action eq 'agregar_doc'){
	
	# Porción de código para levantar el archivo seleccionado
	#-----------------------------------------------------------------------------------------------------------------------------
	$CGI::POST_MAX = 1024 * 100000;  
	my $upload_dir = "../../";  
	$query = new CGI;  
	my $filename ="";
	my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
	$mon += 1;
	my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
	#----------------------------------------------------------------------------------------------------------------------------- 
	
	if ($query->param('timg'))
		{$tipo_imagen = $query->param('timg');}
		
	if ($query->param('parada'))
		{$id_parada_input = $query->param('parada');}
	
}
# if (!($action))
	# {$action = "add";}

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

# -- --------------------------------------
# --  Cargo objetos
# -- --------------------------------------
my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
my $sucursalaux		= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input);
my $facturaaux		= Tango::Factura->new($conexionbd->conexion());
$facturaaux->setProperty('sucursal_dblink', $sucursalaux->getProperty('dblink'));
my $ncaux			= Tango::NC->new($conexionbd->conexion());
$ncaux->setProperty('sucursal_dblink', $sucursalaux->getProperty('dblink'));
my $proveedoraux;
my $comprobanteweb_aux;
my $comprobante_aux;
my $rec_linea_item;


if ( $action eq 'add') 
{
			
	#Traigo datos del item y su proveedor
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -> action ADD  cargo datos antes del presentopantalla!!. <br>');
	$rec_linea_item	= $operacionaux->GetDatosLinea($action, $id_parada_input, $id_linea_input);	
	
	$proveedoraux	= Ope::Prestador->new($conexionbd->conexion(), $id_sucursal_input,
												$rec_linea_item->{'id_proveedor'});
	
	my $comprev = &existenComprobantes(	$conexionbd->conexion(), 
										$proveedoraux->getProperty('cod_ext_proveedor'), 
										$id_operacion_input);	
										
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -> action ADD comprev --> '  . $comprev . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -> action ADD id_comprobante --> x'  . $forminput->getfield('id_comprobante') . 'x<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -> action ADD selectcomp --> '  . $selectcomp . 'x<br>');
	if ( $comprev ) 
		{ 
			if ( $selectcomp )
				{	$action = 'add';} 
			else 
				{ $action = 'select_comp';} 
		}		
	else 
		{$action = 'add';}
}
	
&PresentoPantalla($action, $txt_errores);
	
exit 1;



sub PresentoPantalla{
	my $action 			= shift;
	my $txt_errores 	= shift;
	my $p_listado		= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	
	
		
	my $camposform;
		
	if ($action eq "add")
		{
			my $tempform = Std::Template->new();
			my $validaciones="";
			my $obj_oc;
			my $hidden_html = "";
			my $id_tipo_comp_afip = "";
			
			if ( $forminput->getfield('id_comprobante') )
			{
				$Std::Config::debugging_digikol->ShowOnDebug(' COMPROBANTE DE LA WEB !!!!  <br>');
				## Entro a cargar el comprobante que  entro x la web. 
				$rec_linea_item	= $operacionaux->GetDatosLinea($action, $id_parada_input, $id_linea_input);	
				$proveedoraux	= Ope::Prestador->new($conexionbd->conexion(), $id_sucursal_input,
												$rec_linea_item->{'id_proveedor'});
				### Cargo el objeto comprobante de la web
				$comprobanteweb_aux = Cmp::Comprobantes_Web->new($conexionbd->conexion(),  $forminput->getfield('id_comprobante') );
				$tipo_comprobante 	= $comprobanteweb_aux->getProperty('cod_tipo_comprobante');
				$id_tipo_comp_afip 	= $comprobanteweb_aux->getProperty('id_tipo_comp_afip');

			}	
			
			$Std::Config::debugging_digikol->ShowOnDebug('COMPROBANTE ---> ' . $tipo_comprobante . ' <br>');
			&muestroInfoCabecera( \$camposform, $operacionaux, $proveedoraux, 
									$sucursalaux, $id_parada_input, $id_linea_input, 
									$rec_linea_item, $tipo_comprobante , $action);
									
		
			if ( $tipo_comprobante eq 'FAC' )
			{
				$tempform->setruta($Ope::Config::formaddcomprobantes);
				$tempform->setheaderhtml(0);

				# Cargo el objeto OC
				$obj_oc		= Tango::OC->new($conexionbd->conexion(), $id_sucursal_input, $rec_linea_item->{'id_oc_tango'});
				$obj_oc->setProperty('obj_operacion', $operacionaux);
				
				if ($forminput->getfield('id_comprobante')) {
					$camposform->{'tipo_comp'} 	= 'FAC';
				}else{
					$camposform->{'tipo_comp'} = &armoComboTipoDebito($operacionaux->getProperty('id_sucursal'));
    				$tipo_comprobante = $forminput->getfield('tipo_comp') || 'FAC'; 
				}


			
			} elsif ( $tipo_comprobante eq 'ND' )
			{
				$tempform->setruta($Ope::Config::formaddcomprobantes);
				$tempform->setheaderhtml(0);
		
				# Cargo el objeto OC
				$obj_oc		= Tango::OC->new($conexionbd->conexion(), $id_sucursal_input, $rec_linea_item->{'id_oc_tango'});
				$obj_oc->setProperty('obj_operacion', $operacionaux);
				$camposform->{'tipo_comp'} 	= 'ND';
			
			} else 
			{
				$tempform->setruta($Ope::Config::formaddcomprobantesNC);
				$tempform->setheaderhtml(0);
	
				###$camposform->{'tipo_comp'} 		= 'NC';
				my $nc_credito;
				if (!$forminput->getfield('id_comprobante')){
					$nc_credito = 1;
				}
				($camposform->{'tipo_comp'}, $camposform->{'script_combo'}) = &armoComboTipoCredito($operacionaux->getProperty('id_sucursal'), $nc_credito);	
				$camposform->{'id_sucursal'}	= $sucursalaux->getProperty('nombre_sucursal');
				$camposform->{'proveedor'}		= $proveedoraux->getProperty('descripcion');
						
			}
			
			if (  $forminput->getfield('id_comprobante') )
			{
				($txt_errores, $hidden_html) = &cargoComprobante($comprobanteweb_aux, \$camposform );
				
				my $query      = Std::Query->new($conexionbd->conexion());
				
				my $queryst="
							SELECT empresa_nombre, empresa_base, dir_docum 
								FROM " . $Cmp::Config::tablaempresas  . "  e 
								WHERE id_sucursal = " . $id_sucursal_input. " 
						";
				my $query_rec = $query->queryrecord($queryst);
				my $dir_docum 		= $query_rec->{'dir_docum'};
				
				my $cod_barras = $camposform->{'cod_barras'};
				my $new_path;	
				my $full_route;
				
				if ($id_sucursal_input eq '10'){
					$full_route = $Cmp::Config::dirimagenesweb_ush.'/'.$cod_barras.".".$Cmp::Config::ext_img_web;
				}else{
					$new_path = Ope::Documento->getImgRoute($cod_barras);
					$full_route = $Cmp::Config::dirimagenes  . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;
				}
				
				if (-e $full_route){
				

					my $src = $Cmp::Config::urlimagenesweb . "/" . $dir_docum . '/' .$new_path.$cod_barras.".".$Cmp::Config::ext_img_web;
					
					$camposform->{'preview_pdf'} =	'<iframe id="pdfViewer"  src = "/share/scripts/viewerjs-0.5.8/ViewerJS/?zoom=1.10#' .$src.'" width="100%" height="450" allowfullscreen webkitallowfullscreen></iframe>';
				}else{
					$camposform->{'preview_pdf'} =	"";
				}
			}
			else
			{  
			
				$camposform->{'preview_pdf'} =	'<iframe id="pdfViewer" style="display: none" src = "" width="100%" height="450" allowfullscreen webkitallowfullscreen></iframe>';
				
				#==== Nro de  comprobante
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','n_comp');
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$atributos->{'size'}='14';
				$atributos->{'maxlength'}='14';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','tipo_comprobante');
				$campoaux->setproperty('nulos','N');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'n_comp'}	= $campoaux->gethtml();
				
				# cod_comp
				my $v_combo_cod_comp		= &armoComboCodcomp('cod_comp',$id_tipo_comp_afip, $tipo_comprobante, $id_sucursal_input);	
				$camposform->{'cod_comp'} 	= $v_combo_cod_comp->gethtml();
				
				#==== Fecha de Emisión del comprobante
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','fecha_emis');
				$campoaux->setproperty('value',$forminput->getfield('fecha_emis'));
				my $atributos=undef;
				$atributos->{'size'}='12';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','fecha');
				$campoaux->setproperty('helper','calendario');
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'fecha_emis'}	= $campoaux->gethtml();
				
				# Tipo de moneda
				my $v_combo_tipo_mon		= &armoComboTipoMoneda('mon_cte',$forminput->getfield('mon_cte'), $id_sucursal_input);	
				$camposform->{'mon_cte'} 	= $v_combo_tipo_mon->gethtml();
				
				if ( $id_sucursal_input == 1 or  $id_sucursal_input == 7 or  $id_sucursal_input == 8 or  $id_sucursal_input == 10 )
				{
					#==== Campo de Cotización
					my $numero = Std::Numero->new(0);
					my $content	= $numero->FormatoNumero('NUMERO');

					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','cotizacion');
					$campoaux->setproperty('value',$content);
					my $atributos=undef;
					$atributos->{'size'}='10';
					###$atributos->{'maxlength'}='6';
					$atributos->{'maxlength'}='8';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$campoaux->setproperty('nulos','N');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'cotizacion'} 	= $campoaux->gethtml();
				} else {
					#==== Campo de Cotización
					my $numero = Std::Numero->new(1);
					my $content	= $numero->FormatoNumero('NUMERO');

					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','cotizacion');
					$campoaux->setproperty('value',$content);
					my $atributos=undef;
					$atributos->{'size'}='10';
					##$atributos->{'maxlength'}='6';
					$atributos->{'maxlength'}='8';
					$atributos->{'readonly'}='enable';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$campoaux->setproperty('nulos','N');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'cotizacion'} 	= $campoaux->gethtml();
				}	
							
				#==== Importe
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','importe');
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$atributos->{'size'}='13';
				$atributos->{'maxlength'}='13';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','decimal');
				$campoaux->setproperty('nulos','N');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'importe'}	= $campoaux->gethtml();
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','cod_barras');
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$atributos->{'size'}='13';
				$atributos->{'maxlength'}='13';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','uppercase');
				$campoaux->setproperty('nulos','N');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'cod_barras'}	= $campoaux->gethtml();
				
				
				if ( $id_sucursal_input eq 1 || $id_sucursal_input eq 7 || $id_sucursal_input eq 10 )
				{
					
					$camposform->{'tit_perc_ib'} 	= 'Percepción IB:';
					$camposform->{'tit_perc_ib2'} 	= 'Percepción IB:';
					$camposform->{'tit_perc_ib3'} 	= 'Percepción IB:';
					$camposform->{'tit_perc_iva'} 	= 'Percepción I.V.A:';
					$camposform->{'tit_perc_gcia'} 	= 'Percepción Gcias:';
					
					$camposform->{'tit_imp_ib'} 		= 'Importe:';
					$camposform->{'tit_imp_ib2'} 		= 'Importe:';
					$camposform->{'tit_imp_ib3'} 		= 'Importe:';
					$camposform->{'tit_imp_piva'} 		= 'Importe:';
					$camposform->{'tit_imp_perc_gcia'} 	= 'Importe:';
				
				
					#==== Importe del impuesto IB	
					# Condición impositiva
					my $sucursalaux 					= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);
					$facturaaux->setProperty('id_sucursal', 	$id_sucursal_input);
					$facturaaux->setProperty('sucursal_dblink', $sucursalaux->getProperty('dblink'));
					my $v_combo_importe					= $facturaaux->getCuentaComprasIB('cod_cuenta_ib');
					$camposform->{'cod_cuenta_ib'} 		= $v_combo_importe->gethtml();
				
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','importe_ib');
					$campoaux->setproperty('value','');
					my $atributos=undef;
					$atributos->{'size'}='13';
					$atributos->{'maxlength'}='13';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'importe_ib'}	= $campoaux->gethtml();
				
					# Condición impositiva 2
					my $v_combo_importe					= $facturaaux->getCuentaComprasIB('cod_cuenta_ib2');
					$camposform->{'cod_cuenta_ib2'} 		= $v_combo_importe->gethtml();
				
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','importe_ib2');
					$campoaux->setproperty('value','');
					my $atributos=undef;
					$atributos->{'size'}='13';
					$atributos->{'maxlength'}='13';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'importe_ib2'}	= $campoaux->gethtml();
				
					# Condición impositiva 3
					my $v_combo_importe					= $facturaaux->getCuentaComprasIB('cod_cuenta_ib3');
					$camposform->{'cod_cuenta_ib3'} 		= $v_combo_importe->gethtml();
				
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','importe_ib3');
					$campoaux->setproperty('value','');
					my $atributos=undef;
					$atributos->{'size'}='13';
					$atributos->{'maxlength'}='13';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'importe_ib3'}	= $campoaux->gethtml();
				
					#==== Importe del impuesto Perc IVA	
					my $v_combo_importe						= $facturaaux->getCuentaCompras('cod_cuenta_iva', 'IVA');
					$camposform->{'cod_cuenta_iva'} 		= $v_combo_importe->gethtml();
					
					
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','importe_iva_perc');
					$campoaux->setproperty('value','');
					my $atributos=undef;
					$atributos->{'size'}='13';
					$atributos->{'maxlength'}='13';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'importe_iva_perc'}	= $campoaux->gethtml();
					
					#==== Importe del impuesto Perc GANANCIAS
					my $v_combo_importe						= $facturaaux->getCuentaCompras('cod_cuenta_perc_gcia', 'PERC_GCIA');
					$camposform->{'cod_cuenta_perc_gcia'} 	= $v_combo_importe->gethtml();
					
					
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','importe_perc_gcia');
					$campoaux->setproperty('value','');
					my $atributos=undef;
					$atributos->{'size'}='13';
					$atributos->{'maxlength'}='13';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'importe_perc_gcia'}	= $campoaux->gethtml();
					
				}else{
				
					$camposform->{'tit_perc_ib'} 	= '';
					$camposform->{'tit_perc_iva'} 	= '';
					
					$camposform->{'tit_imp_ib'} 	= '';
					$camposform->{'tit_imp_piva'} 	= '';
					
					$camposform->{'cod_cuenta_ib'} 		= '';
					$camposform->{'importe_ib'}			= '';
					$camposform->{'cod_cuenta_iva'} 	= '';
					$camposform->{'importe_iva_perc'}	= '';
					
					$camposform->{'tit_perc_ib2'} 	= '';
					$camposform->{'tit_imp_ib2'} 	= '';
					$camposform->{'cod_cuenta_ib2'} 		= '';
					$camposform->{'importe_ib2'}			= '';
					
					$camposform->{'tit_perc_ib3'} 	= '';
					$camposform->{'tit_imp_ib3'} 	= '';
					$camposform->{'cod_cuenta_ib3'} 		= '';
					$camposform->{'importe_ib3'}			= '';
				
					$camposform->{'tit_perc_gcia'} 			= '';
					$camposform->{'cod_cuenta_perc_gcia'} 	= '';
					$camposform->{'tit_imp_perc_gcia'} 		= '';
					$camposform->{'importe_perc_gcia'}		= '';
				
				}
			}																				  
			$Std::Config::debugging_digikol->ShowOnDebug('antesdearmartablarenglones <br>');
			
			if ( $tipo_comprobante eq 'FAC' or $tipo_comprobante eq 'ND')
			{
				$camposform->{'tabla_items_oc'} = &armoTablaRenglonesOc( $obj_oc, $rec_linea_item->{'id_linea_oc_tango'} );
			}
			
			#==== Campo t_comp Oculto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_txt_errores');
			$tag->setproperty('value', $txt_errores);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			my $campo_hidden = ' ' . $tag->gethtml();
			
			#==== Campo id_sucursal Oculto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_sucursal_hidden');
			$tag->setproperty('value', $id_sucursal_input);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			my $campo_hidden = ' ' . $tag->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores . $campo_hidden;		
			$facturaaux->setProperty('id_sucursal', 	$id_sucursal_input);
			$facturaaux->setProperty('COD_PROVEE', 	$proveedoraux->getProperty('cod_ext_proveedor'));

			my $checked = 0;
			if ( $facturaaux->esProveedorAutorizado()){
				$checked = 1;
			}
			
			
			#==== Generar checkbox
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','cb_aprobado');
			$campoaux->setproperty('value',1);
			my $atributos=undef;
			$campoaux->setproperty('checked',$checked);
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'cb_aprobado'}	= $campoaux->gethtml();

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html;
			
		
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=agregar&id=' . $id_operacion_input . '&parada='
											. $id_parada_input . '&linea=' . $id_linea_input . '&tcomp=' . $tipo_comprobante . 
											'&id_sucursal=' . $id_sucursal_input;

			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "select_comp")
		{
			my $tempform = Std::Template->new();
			my $validaciones="";
			
			
			$tempform->setruta($Ope::Config::formselectcomprobante);
			$tempform->setheaderhtml(0);
			
			$Std::Config::debugging_digikol->ShowOnDebug('ACCION ---> ' . $action . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR ---> ' . $proveedoraux->getProperty('cod_ext_proveedor') . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('OPERACION ---> ' . $operacionaux->getProperty('id_operacion') . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('SUCURSALAUX ---> ' . $sucursalaux->getProperty('id_sucursal') . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('ID PARADA INPUT ---> ' . $id_parada_input . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('LINEA ---> ' . $id_linea_input . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('ITEM  ---> ' . $rec_linea_item->{'id_item'} . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('TIPO COMPROBANTE  ---> ' . $tipo_comprobante . ' <br>');
			&muestroInfoCabecera( \$camposform, $operacionaux, $proveedoraux, 
									$sucursalaux, $id_parada_input, $id_linea_input, 
									$rec_linea_item, $tipo_comprobante , $action);
									
							
			#==== 	
			# Traigo comprobantes pendientes
			my $comprobante_aux 				= Cmp::Comprobantes_Web->new($conexionbd->conexion());
			$camposform->{'tit_comprobantes'}	= "Comprobantes pendientes: ";
			my $v_combo_comprobantes			= $comprobante_aux->getComboCompPend($id_operacion_input, 
														$proveedoraux->getProperty('cod_ext_proveedor'));
			$camposform->{'id_comprobante'}		= $v_combo_comprobantes;
			$camposform->{'txt_errores'}		= $txt_errores;		
			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
		
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes 
											. '?action=add&id=' . $id_operacion_input 
											. '&parada='		. $id_parada_input 
											. '&linea=' 		. $id_linea_input 
											. '&id_sucursal=' 	. $id_sucursal_input
											. '&tcomp=' 		. $tipo_comprobante
											. '&selectcomp=1';

			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "agregar")
		{			
		    
		    my $result  			= "";
			my $error   			= 'N';
			my $importe_to_reng		= "";
			my $v_ncomp_in_c		= 0;
			my $v_comprobante_size 	= 0;
			my $tipo_c 				= "";
			my $provee_ext 			= "";
			my $v_tcomp 			= "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('TXT ERRORES ---> ' . $forminput->getfield('h_txt_errores') . ' <br>');

			
			if ( !$forminput->getfield('h_txt_errores'))
  			{
			
				my $facturaaux		= Tango::Factura->new($conexionbd->conexion());
				my $ncaux			= Tango::NC->new($conexionbd->conexion());
				my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);
				my $rec_linea_item	= $operacionaux->GetDatosLinea($action, $id_parada_input, $id_linea_input);	
				my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion(),
														$id_sucursal_input, $rec_linea_item->{'id_proveedor'});
				my $comprobanteWebaux;						
				my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
				$proveedoraux->getDatosCondComprPrestador();
				$facturaaux->setProperty('id_sucursal', 	$id_sucursal_input);
				$facturaaux->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));

				$provee_ext = substr($rec_provee_tango->{'n_cuit'}, 0,2); # Obtengo los dos primeros dígitos del CUIT. 
				$Std::Config::debugging_digikol->ShowOnDebug('VALOR CUIT PORCION ---> ' . $provee_ext . ' <br>');
				
				my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
				$documentoaux->setProperty('id_sucursal', $id_sucursal_input);	
				if ( $forminput->getfield('h_id_comprobante'))
				{
					$forminput->setfield('n_comp',  	$forminput->getfield('h_n_comp'));
  					$forminput->setfield('cod_barras',  $forminput->getfield('h_cod_barras'));
				}
				
				$documentoaux->setProperty('id_imagen', $forminput->getfield('cod_barras'));	
			
				### Validación si existe Imagen con este nombre.
				if ($forminput->getfield('tipo_comp') ne 'NCI')
				{
					if ( $documentoaux->existeImagen() )
					{		$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
							$txt_errores .="<br> La imagen ya fue cargada para otro comprobante. <br>";
					} 
				}
				my $id_imagen_ncis = "";
				my $v_nro_comp = $forminput->getfield('n_comp');
				my $v_cod_comp = $forminput->getfield('cod_comp');
				my $v_nro_comp = $forminput->getfield('n_comp');			
				
				if ( $forminput->getfield('tipo_comp') eq 'NCI')
				{
					$tipo_comprobante 	= 'NCI';
					$v_tcomp 			= 'NCI';
					$v_nro_comp 			= $ncaux->generoNroNCI();
				}
				if ( $forminput->getfield('tipo_comp') eq 'ND')
				{
					$tipo_comprobante 	= 'ND';
					$v_tcomp 			= 'N/D';
				}
				
				
				if ( $tipo_comprobante eq 'NC')
					{	$v_tcomp = 'N/C';}
				else
					 {	$v_tcomp = $tipo_comprobante;	}
					
				$tipo_c = substr($v_nro_comp, 0, 1); # retorna la letra del comprobante.
				$Std::Config::debugging_digikol->ShowOnDebug('VALOR LETRA COMPROBANTE ---> ' . $tipo_c . ' <br>');
				if ( $tipo_comprobante ne 'NCI' &&  !$forminput->getfield('h_id_comprobante'))
				{
					### No es NCI
					### Acá puede que la imagen no esté....en ese caso ver de setear el campo sucursal.
					$Std::Config::debugging_digikol->ShowOnDebug('Codigo de barras ---> ' . $forminput->getfield('cod_barras') . ' <br>');
												
					### VER TEMA COMPROBANTES DE LA BASE DE CMPS 
					my $comprobanteaux  = Cmp::Comprobantes->new($conexionbd->conexion());
					my ( $itipo_comp, $inro_comp, $iid_sucursal, $icod_provee, $iid_empresa) = 
									$comprobanteaux->GetComprobanteISA($forminput->getfield('cod_barras'));
					
					if ( !$documentoaux->existeArchivoImagen($forminput->getfield('cod_barras')))
					{		$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
							$txt_errores .="<br> La imagen no fue escaneada.. <br>";
					} 
					
					$v_comprobante_size = length($forminput->getfield('n_comp'));
					if (  $v_comprobante_size < $Tango::Config::size_comprob )
					{
							$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
							$txt_errores .="<br> El nro. de comprobante debe tener al menos 14 caracteres. <br>";
					}
									
					if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
					{
							$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
							$txt_errores .="<br> Se debe cargar la cotización. <br>";
					}
						
					my $itipo_comp_clean = $itipo_comp;
					$itipo_comp_clean =~ s/\///g;
					my $v_tcomp_clean = $v_tcomp;
					$v_tcomp_clean =~ s/\///g;

					if ( ($itipo_comp_clean ne $v_tcomp_clean && $itipo_comp) || ( $inro_comp ne $forminput->getfield('n_comp') && $inro_comp))
					{
							$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('itipo ' . $itipo_comp . ' <br>');
							$Std::Config::debugging_digikol->ShowOnDebug('inro_comp ' . $inro_comp . ' <br>');
							$txt_errores .="<br> La imagen cargada está asociada al comprobante: " . 
												$itipo_comp. " " . $inro_comp . " y quiere cargarse al : " .
												$v_tcomp . " ". $forminput->getfield('n_comp') . " <br>";
					}

					### agregado
					if ($iid_sucursal ne $id_sucursal_input && $iid_empresa)
					{
							$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('iid_empresa ' . $iid_empresa . ' <br>');
							$txt_errores .="<br> La imagen cargada está asociada a otra empresa. " 	. " <br>";
					}
			
					## Esto está en producción - PROBAR!!!!! MQ 19052015
			
					if ($icod_provee  ne $proveedoraux->getProperty('cod_ext_proveedor') && $icod_provee)
					{
							$error = 'Y';
							$Std::Config::debugging_digikol->ShowOnDebug('icod_provee ' . $icod_provee . ' <br>');
							$txt_errores .="<br> El comprobante escaneado está asociado al proveedor: " .  $icod_provee	. " <br>";
					}
				}		
				if ( $tipo_comprobante eq 'FAC' or $tipo_comprobante eq 'ND' )
				{
					
					##SI EL TIPO DE COMPROBANTE ES ND EL OBJETO SE SIGUE LLAMANDO FACTURAAUX, PERO VA AL ND.PM
					$documentoaux->setProperty('observaciones', 	'FACTURA PROVEEDOR' );

					if ($tipo_comprobante eq 'ND'){
						$facturaaux		= Tango::ND->new($conexionbd->conexion());
					
						$facturaaux->setProperty('id_sucursal', 	$id_sucursal_input);
						$facturaaux->setProperty('id_operacion', 	$id_operacion_input);
						$facturaaux->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));
						$documentoaux->setProperty('observaciones', 	'DEBITO PROVEEDOR' );

					}
					# VALIDACIONES 
					## Validacion importe factura sea igual al importe en items más las retenciones
					
					($importe_to_reng, $facturaaux)	= &calculoImporteRenglonesFac( $forminput , $facturaaux);

					$Std::Config::debugging_digikol->ShowOnDebug('Total Factura segun renglones: ' . $importe_to_reng . ' <br>');
					
					my $importe_total = 0.0;
					$importe_total = 	$importe_to_reng  + 
										$forminput->getfield('importe_ib') 		+ 
										$forminput->getfield('importe_ib2') 	+ 
										$forminput->getfield('importe_ib3') 	+ 
										$forminput->getfield('importe_iva_perc') +
										$forminput->getfield('importe_perc_gcia'); 
					my $importe_factura = 0.0; 
					$importe_factura = $forminput->getfield('importe');
					$Std::Config::debugging_digikol->ShowOnDebug('Total Factura reng: (' . $importe_total . ') <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Fecha Emision Fact: (' . $forminput->getfield('fecha_emis') . ') <br>');
					if ( ! equal($importe_total, $importe_factura , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
					{
						$error = 'Y';
						$txt_errores .="<br> El importe total de la factura no coincide con el total de los renglones <br>";
					}
					$Std::Config::debugging_digikol->ShowOnDebug('categoria iva proveedor : ' . $rec_provee_tango->{'cond_iva'} . ' <br>');
					
					## En producción está solo esta línea
					##$facturaaux->setProperty('FECHA_EMIS', $forminput->getfield('fecha_emis'));
					### 19052015 MQ!.
					
					## AGREGADO EL 10/12/2013
					#$facturaaux->setProperty('FECHA_EMIS', $forminput->getfield('fecha_emis'));
					#my $fecha_emision 		= Std::Fecha->new($forminput->getfield('fecha_emis'));
					#$facturaaux->setProperty('FECHA_EMIS', 		$fecha_emision->getFecha('DB'));
					### AGREGADO  EL 10/12/2013
					$facturaaux->setProperty('LOG_USUARIO', 	$usuario->getcampo('id_usuario'));
					$facturaaux->setProperty('COD_PROVEE', 		$proveedoraux->getProperty('cod_ext_proveedor'));
					$facturaaux->setProperty('NOM_PROVEE', 		$proveedoraux->getProperty('descripcion'));
					$facturaaux->setProperty('DIAS_A_VENCER', 	$proveedoraux->getProperty('a_vencer'));
					
					
					if ( $proveedoraux->getProperty('cond_compr') )
						{	$facturaaux->setProperty('COND_COMPR', 	$proveedoraux->getProperty('cond_compr'));}
					#### Seteo campo de paso al subdiario de IVA COMPRAS
					$Std::Config::debugging_digikol->ShowOnDebug('COD_PROVEE : ' . $proveedoraux->getProperty('cod_ext_proveedor') . ' <br>');
			
					### Hay proveedores y/o tipos de comprobante que no se registran en el iva compras. esta rutina lo controla
					if ( &quitarCompdeIVAComp( $conexionbd->conexion(), $id_sucursal_input,  $facturaaux->getProperty('COD_PROVEE')	, $tipo_c	))
					{
							## Es proveedor isa - Lo seteo en No.
							$facturaaux->setProperty('INF_IVA', 'N');
					}	
						
					$Std::Config::debugging_digikol->ShowOnDebug('INF_IVA : ' .  $facturaaux->getProperty('INF_IVA') . ' <br>');
					if ( $provee_ext eq '55')
					{
						### El ser proveedores del exterior las operaciones son siempre exentas
						### independientemente del tipo de comprobante.
						### tipo de operación exenta
						$facturaaux->setProperty('RG_3685_TIPO_OPERACION_COMPRAS', 	'X');
						$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '019');
					} else 
					{
						### Para definir el tipo de comprobante, me fijo el comprobante porque no es del exterior.
						if ( $tipo_c eq 'A')
							{	
								if ( $v_cod_comp eq '2' )
								{	
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '202');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '201');	
									}
								} else { 
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '002');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '001');	
									}
								}
							}			
						elsif ( $tipo_c eq 'B')
						{
							if ( $v_cod_comp eq '2' )
								{
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '207');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '206');	
									}
								} else { 
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '007');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '006');	
									}								}
							#if (&quitarCompdeIVAComp( $conexionbd->conexion(), $id_sucursal_input,  $facturaaux->getProperty('COD_PROVEE')	, 	$tipo_c	))
							#			{$facturaaux->setProperty('INF_IVA', 'N');}	
						} 	
						elsif ( $tipo_c eq 'C')
						{	
							if ( $v_cod_comp eq '2' )
								{
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '212');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '211');	
									}
								} else { 
									if ($tipo_comprobante eq 'ND'){
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '012');	
									}else{
										$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '011');	
									}								
							}
						} 
						elsif ( $tipo_c eq 'E')
						{	
							if ($tipo_comprobante eq 'ND'){
									$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '020');	
								}else{
									$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '019');	
							}
						} 
						elsif ( $tipo_c eq 'X' or $tipo_c eq 'R' or $tipo_c eq 'L')
						{	$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '099');} 
						elsif ( $tipo_c eq 'M')
						{	
							if ($tipo_comprobante eq 'ND'){
									$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '052');	
								}else{
									$facturaaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '051');	
							}
						} 
						else {
							$error = 'Y';
							$txt_errores .="<br> No hay codigo de comprobante RG_3685 definido para la letra " . 	$tipo_c . "<br>";
						}
												
					} ### end fi - proveedores locales o del exterior.
					
					
					$Std::Config::debugging_digikol->ShowOnDebug(' PROVEE EXT : ' . $provee_ext .  ' - LETRA COMP:'   . $tipo_c . 
																' - CITI_OPERA: -->' . $facturaaux->getProperty('CITI_OPERA') . '<br>');
					
					$facturaaux->setProperty('CAT_IVA', 				$rec_provee_tango->{'cond_iva'});
					$facturaaux->setProperty('COD_SECTOR', 		'');
					$facturaaux->setProperty('COD_CLASIF', 			$operacionaux->getProperty('nro_ext_operacion'));
					$facturaaux->setProperty('SC_COD_CLASIF', 	$operacionaux->getProperty('nro_ext_operacion'));
					$facturaaux->setProperty('COTIZACION', 		$forminput->getfield('cotizacion'));
					$facturaaux->setProperty('FECHA_EMIS', 		$forminput->getfield('fecha_emis'));
					$facturaaux->setProperty('ID_MODELO_ASIENTO_CP', 1);
					$facturaaux->setProperty('SC_DIFERENCIA',   '' ); 
					
					#### ANALIZO SI ES UNA OPERACION COFCO
					if ( $operacionaux->getProperty('cofco') eq 'O' ) {
						$facturaaux->setProperty('COD_GASTO', '001');
					} elsif ( $operacionaux->getProperty('cofco') eq 'C' ) {
						$facturaaux->setProperty('COD_GASTO', '002');
					}else {
						$facturaaux->setProperty('COD_GASTO', '');
					}
						
					### Se les debe restar a los importes exentos los importes de las percepciones
					### corregido el 17/10/2014
					my $total_exento = $forminput->getfield('importe') - ( 	$forminput->getfield('importe_ib') 			+ 
																			$forminput->getfield('importe_ib2') 		+ 
																			$forminput->getfield('importe_ib3') 		+ 
																			$forminput->getfield('importe_iva_perc') 	+
																			$forminput->getfield('importe_perc_gcia'));
					$facturaaux->setProperty('IMPORTE_EX', $total_exento);	
					$facturaaux->setProperty('SUBT_EXENT', $total_exento);	
					if ($forminput->getfield('cod_cuenta_ib') && ( $forminput->getfield('cod_cuenta_ib') eq $forminput->getfield('cod_cuenta_ib2') ||
																$forminput->getfield('cod_cuenta_ib') eq $forminput->getfield('cod_cuenta_ib3') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}	

					if ($forminput->getfield('cod_cuenta_ib2') && ( $forminput->getfield('cod_cuenta_ib2') eq $forminput->getfield('cod_cuenta_ib') ||
																$forminput->getfield('cod_cuenta_ib2') eq $forminput->getfield('cod_cuenta_ib3') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}

					if ($forminput->getfield('cod_cuenta_ib3') && ( $forminput->getfield('cod_cuenta_ib3') eq $forminput->getfield('cod_cuenta_ib') ||
																$forminput->getfield('cod_cuenta_ib3') eq $forminput->getfield('cod_cuenta_ib2') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}	

					## 
					## Verifico que coloque importe si cargo una Percepcion
					if ($forminput->getfield('cod_cuenta_ib') &&  !$forminput->getfield('importe_ib') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}

					if ($forminput->getfield('cod_cuenta_ib2') &&  !$forminput->getfield('importe_ib2') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}

					if ($forminput->getfield('cod_cuenta_ib3') &&  !$forminput->getfield('importe_ib3') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
					
					if ($forminput->getfield('cod_cuenta_iva') &&  !$forminput->getfield('importe_iva_perc') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
					
					if ($forminput->getfield('cod_cuenta_perc_gcia') &&  !$forminput->getfield('importe_perc_gcia') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
								
					##$facturaaux->setProperty('A_COD_CUENTA_PERC', $cuentaib[0]);
					$facturaaux->setProperty('A_COD_IMPUESTO_PERC',$forminput->getfield('cod_cuenta_ib'));
					$facturaaux->setProperty('A_IMPORTE_IB', 	$forminput->getfield('importe_ib'));
					
					##$facturaaux->setProperty('A_COD_CUENTA_PERC2', $cuentaib2[0]);
					$facturaaux->setProperty('A_COD_IMPUESTO_PERC2', $forminput->getfield('cod_cuenta_ib2'));
					$facturaaux->setProperty('A_IMPORTE_IB2', 	$forminput->getfield('importe_ib2'));
					
					##$facturaaux->setProperty('A_COD_CUENTA_PERC3', $cuentaib3[0]);
					$facturaaux->setProperty('A_COD_IMPUESTO_PERC3',$forminput->getfield('cod_cuenta_ib3'));
					$facturaaux->setProperty('A_IMPORTE_IB3', 	$forminput->getfield('importe_ib3'));
					
					
					$facturaaux->setProperty('A_COD_CUENTA_IVA_PERC', $forminput->getfield('cod_cuenta_iva'));
					$facturaaux->setProperty('A_IMPORTE_IVA_PERC', 	$forminput->getfield('importe_iva_perc'));
					
					$facturaaux->setProperty('A_COD_CUENTA_PERC_GCIA', $forminput->getfield('cod_cuenta_perc_gcia'));
					$facturaaux->setProperty('A_IMPORTE_PERC_GCIA', 	$forminput->getfield('importe_perc_gcia'));
					
					## Adjunto Id de imagen a la factura, la grabo en tango en el campo leyenda
					$facturaaux->setProperty('LEYENDA', 	$forminput->getfield('cod_barras'));
					if ( $forminput->getfield('mon_cte') eq '0') {
						$facturaaux->setProperty('IMPORTE_TO',  sprintf("%.2f",$forminput->getfield('importe')
																			* $forminput->getfield('cotizacion')));	
						$facturaaux->setProperty('UNIDADES',   $forminput->getfield('importe'));										 
					} else {
						$facturaaux->setProperty('IMPORTE_TO', $forminput->getfield('importe'));
						$facturaaux->setProperty('UNIDADES',   sprintf("%.2f",$forminput->getfield('importe') / $forminput->getfield('cotizacion')));					
					}
					
					$facturaaux->setProperty('MON_CTE',    $forminput->getfield('mon_cte'));	
					$facturaaux->setProperty('N_COMP',     $forminput->getfield('n_comp'));	

					if ( $facturaaux->existeFactura() )
					{
						$txt_errores.="<br>La factura ya existe en Tango<br>";
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del comprobante:<br><br>" . $txt_errores;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
					}else{	
						# Inicio el insert del comprobante
						if ( $error eq 'N' ){
							($v_ncomp_in_c , $result )= $facturaaux->insert(); 

						}	
						if ( $result || $error eq 'Y') 
						{ 
							$txt_errores ="<br>La factura no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
							$pantalla .= "<br><br>Para ir a la pantalla de carga de factura <a href=\"" . $Ope::Config::cgicargarcomprobantes . "?action=add&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input .  "&linea=" . $id_linea_input .
												"&tcomp=FAC&id_sucursal=" . $id_sucursal_input . "\">Click Aquí</a>";
						}else
						{	
							if ( $v_ncomp_in_c ) 
							{
								# Grabo relacion codigo de barras con factura.
								##$facturaaux->graboCodBarras($forminput->getfield('cod_barras'), $operacionaux, $usuario->getcampo('id_usuario'));

								$documentoaux->setProperty('id_operacion', 	  	$operacionaux->getProperty('id_operacion') );
								$documentoaux->setProperty('tipo_imagen', 	  	'COMPROBANTE' );
								$documentoaux->setProperty('parada', 			0 );
								$documentoaux->setProperty('linea', 			0 );
								$documentoaux->setProperty('id_item', 			0 );
								$documentoaux->setProperty('t_comp',  			$facturaaux->getProperty('T_COMP') );
								$documentoaux->setProperty('n_comp', 	 		$facturaaux->getProperty('N_COMP'));
								$documentoaux->setProperty('cod_provee',		$facturaaux->getProperty('COD_PROVEE') );
								$documentoaux->setProperty('usuario_attached', 	$usuario->getcampo('id_usuario'));
								$documentoaux->setProperty('observaciones', 	'FACTURA PROVEEDOR' );
								
								$documentoaux->insert_imagen();
								
								##### Hago la aprobación automática cuando el proveedor de esta factura esta en la listado de proveedores.
								if ( $forminput->getfield('cb_aprobado'))
								{
									## verifico que sea un proveedor de autoaprobación
									##
									$facturaaux->setProperty('MONEDA_AUT'		, 'C');
									$facturaaux->setProperty('USUARIO_AUT'		, 'ISA');
									$facturaaux->setProperty('USUARIO_MODIF'	, $usuario->getProperty('id_usuario'));
									$facturaaux->setProperty('FECHA_VTO'	,  $facturaaux->getProperty('FECHA_VTO_T54'));
									
									$result = $facturaaux->aprobar(); 
								
									if ( $result )
									{
										$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Comprobante Creado ! pero no pudo ser aprobada!!. Revisar!!!!.  <br><br>" ;
										$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
									}else {
										$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Comprobante Creado ! <br><br>" ;
										$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
									}
								} else {
									$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Comprobante Creado ! <br><br>" ;
									$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
								}
							}	
							
						}	## fin de if se inserto ok
					} ## Fin de if existe factura.
				} # Fin if facturas.
				else
				{
					## Estoy en una N/C
					$ncaux->setProperty('id_sucursal', 	$id_sucursal_input);
					$ncaux->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));
					$ncaux->setProperty('CAT_IVA', 		$rec_provee_tango->{'cond_iva'});
					$ncaux->setProperty('LOG_USUARIO', 	$usuario->getcampo('id_usuario'));
					$ncaux->setProperty('COD_PROVEE', 	$proveedoraux->getProperty('cod_ext_proveedor'));
					$ncaux->setProperty('NOM_PROVEE', 	$proveedoraux->getProperty('descripcion'));
					$ncaux->setProperty('CUIT', 		$rec_provee_tango->{'n_cuit'});
					if ( $proveedoraux->getProperty('cond_compr') )
						{	$ncaux->setProperty('COND_COMPR', 	$proveedoraux->getProperty('cond_compr'));}
					$ncaux->setProperty('COD_SECTOR', 		'');
					$ncaux->setProperty('COTIZACION', 	$forminput->getfield('cotizacion'));
					$ncaux->setProperty('FECHA_EMIS', 	$forminput->getfield('fecha_emis'));
					
					#### ANALIZO SI ES UNA OPERACION COFCO
					if ( $operacionaux->getProperty('cofco') eq 'O' ) {
						$ncaux->setProperty('COD_GASTO', '001');
					} elsif ( $operacionaux->getProperty('cofco') eq 'C' ) {
						$ncaux->setProperty('COD_GASTO', '002');
					}else {
						$ncaux->setProperty('COD_GASTO', '');
					}
					

					$Std::Config::debugging_digikol->ShowOnDebug('COD_PROVEE : ' . $proveedoraux->getProperty('cod_ext_proveedor') . ' <br>');
						### Hay proveedores y/o tipos de comprobante que no se registran en el iva compras. esta rutina lo controla
					if (&quitarCompdeIVAComp( $conexionbd->conexion(), $id_sucursal_input,  $ncaux->getProperty('COD_PROVEE'), $tipo_c)   or $tipo_comprobante eq 'NCI')

					{
						## Es proveedor isa - Lo seteo en No.
						$ncaux->setProperty('INF_IVA', 'N');
					}
			
					$Std::Config::debugging_digikol->ShowOnDebug('INF_IVA : ' .  $ncaux->getProperty('INF_IVA') . ' <br>');
					if ( $provee_ext eq '55')
					{
						### El ser proveedores del exterior las operaciones son siempre exentas
						### independientemente del tipo de comprobante.
						### tipo de operación exenta
						###$ncaux->setProperty('CITI_OPERA', 'E');
						$ncaux->setProperty('RG_3685_TIPO_OPERACION_COMPRAS', 	'X');
						$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '021');
					} else 
					{
						### Para definir el tipo de comprobante, me fijo el comprobante porque no es del exterior.
						if ( $tipo_c eq 'A')
						{	
							if ( $v_cod_comp eq '2' )
								{
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '203');	
								} else { 
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '003');	
								}
						}	
						elsif ( $tipo_c eq 'B')
						{
							#if (&quitarCompdeIVAComp( $conexionbd->conexion(), $id_sucursal_input,  $ncaux->getProperty('COD_PROVEE')	, 	$tipo_c	))
							#			{$ncaux->setProperty('INF_IVA', 'N');}	

							if ( $v_cod_comp eq '2' )
								{
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '208');	
								} else { 
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '008');	
								}
							
						} 	
						elsif ( $tipo_c eq 'C')
							{	
								if ( $v_cod_comp eq '2' )
								{
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '213');	
								} else { 
									$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '013');	
								}
							} 
						elsif ( $tipo_c eq 'E')
							{ 	$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '021');} 
						elsif ( $tipo_c eq 'X' or $tipo_c eq 'R' or $tipo_c eq 'L')
							{ 	$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '090');} 
						elsif ( $tipo_c eq 'M')
							{ 	$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '053');} 
						elsif ( $tipo_c eq 'P')
							{ 	$ncaux->setProperty('RG_3685_COMPROBANTE_COMPRAS', '');	} 
						else  
						{			
							$error = 'Y';
							$txt_errores .="<br> No hay codigo de comprobante RG_3685 definido para la letra " . 	$tipo_c . "<br>";
						}
					} ## fin if tipo de proveedores. 	
							
					
					$Std::Config::debugging_digikol->ShowOnDebug(' PROVEE EXT : ' . $provee_ext . 
																' - LETRA COMP:'   . $tipo_c . 
																' - CITI_OPERA: -->' . $ncaux->getProperty('CITI_OPERA') . '<br>');
					### Para ASTOR se modifican algunas cosas.
					if ( $id_sucursal_input eq 8 )
						{$ncaux->setProperty('ID_MODELO_ASIENTO_CP', 2);}
					else 
						{ $ncaux->setProperty('ID_MODELO_ASIENTO_CP', 5);}
					$ncaux->setProperty('SC_DIFERENCIA',   '' ); 
					
					### Acá esta mal ....se les debe restar a los importes exentos los importes de las percepciones
					### corregido el 17/10/2014
					my $total_exento = $forminput->getfield('importe') - ( 	$forminput->getfield('importe_ib') + 
																			$forminput->getfield('importe_ib2') + 
																			$forminput->getfield('importe_ib3') + 
																			$forminput->getfield('importe_iva_perc') + 
																			$forminput->getfield('importe_perc_gcia'));
					#$ncaux->setProperty('IMPORTE_EX', 	$forminput->getfield('importe'));	
					#$ncaux->setProperty('SUBT_EXENT', 	$forminput->getfield('importe'));
					$ncaux->setProperty('IMPORTE_EX', 	$total_exento);	
					$ncaux->setProperty('SUBT_EXENT', 	$total_exento);				
					## 
					## Verifico que no duplique la carga de percepciones de IB
					if ($forminput->getfield('cod_cuenta_ib') && ( $forminput->getfield('cod_cuenta_ib') eq $forminput->getfield('cod_cuenta_ib2') ||
																$forminput->getfield('cod_cuenta_ib') eq $forminput->getfield('cod_cuenta_ib3') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}	

					if ($forminput->getfield('cod_cuenta_ib2') && ( $forminput->getfield('cod_cuenta_ib2') eq $forminput->getfield('cod_cuenta_ib') ||
																$forminput->getfield('cod_cuenta_ib2') eq $forminput->getfield('cod_cuenta_ib3') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}
					if ($forminput->getfield('cod_cuenta_ib3') && ( $forminput->getfield('cod_cuenta_ib3') eq $forminput->getfield('cod_cuenta_ib') ||
																$forminput->getfield('cod_cuenta_ib3') eq $forminput->getfield('cod_cuenta_ib2') ))
					{
							$error = 'Y';
							$txt_errores .="<br> No se pueden repetir los codigos de retencion de IB <br>";
					}
					## 
					## Verifico que coloque importe si cargo una Percepcion
					if ($forminput->getfield('cod_cuenta_ib') &&  !$forminput->getfield('importe_ib') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}

					if ($forminput->getfield('cod_cuenta_ib2') &&  !$forminput->getfield('importe_ib2') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}

					if ($forminput->getfield('cod_cuenta_ib3') &&  !$forminput->getfield('importe_ib3') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
					
					if ($forminput->getfield('cod_cuenta_iva') &&  !$forminput->getfield('importe_iva_perc') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
					
					if ($forminput->getfield('cod_cuenta_perc_gcia') &&  !$forminput->getfield('importe_perc_gcia') )
					{
							$error = 'Y';
							$txt_errores .="<br> No se cargo importe de la percepcion ingresada <br>";
					}
					
					
						
					#$ncaux->setProperty('A_COD_CUENTA_PERC', 	$cuentaib[0]);
					$ncaux->setProperty('A_COD_IMPUESTO_PERC', 	$forminput->getfield('cod_cuenta_ib'));
					$ncaux->setProperty('A_IMPORTE_IB', 				$forminput->getfield('importe_ib'));
					#$ncaux->setProperty('A_COD_CUENTA_PERC2', 	$cuentaib2[0]);
					$ncaux->setProperty('A_COD_IMPUESTO_PERC2', 	$forminput->getfield('cod_cuenta_ib2'));
					$ncaux->setProperty('A_IMPORTE_IB2', 				$forminput->getfield('importe_ib2'));
					#$ncaux->setProperty('A_COD_CUENTA_PERC3', 	$cuentaib3[0]);
					$ncaux->setProperty('A_COD_IMPUESTO_PERC3', 	$forminput->getfield('cod_cuenta_ib3'));
					$ncaux->setProperty('A_IMPORTE_IB3', 				$forminput->getfield('importe_ib3'));
					$ncaux->setProperty('A_COD_CUENTA_IVA_PERC',	$forminput->getfield('cod_cuenta_iva'));
					$ncaux->setProperty('A_IMPORTE_IVA_PERC', 		$forminput->getfield('importe_iva_perc'));
					$ncaux->setProperty('A_COD_CUENTA_PERC_GCIA',	$forminput->getfield('cod_cuenta_perc_gcia'));
					$ncaux->setProperty('A_IMPORTE_PERC_GCIA', 		$forminput->getfield('importe_perc_gcia'));
									
					if ( $v_tcomp eq 'N/C')
						{ $ncaux->setProperty('LEYENDA', 		$forminput->getfield('cod_barras'))};
						
					$ncaux->setProperty('COD_CLASIF', 			$operacionaux->getProperty('nro_ext_operacion'));
					
					
					if ( $forminput->getfield('mon_cte') eq '0') {
						$ncaux->setProperty('IMPORTE_TO',  sprintf("%.2f",$forminput->getfield('importe')
															* $forminput->getfield('cotizacion')));	
						$ncaux->setProperty('UNIDADES',   $forminput->getfield('importe'));										 
					} else {
						$ncaux->setProperty('IMPORTE_TO', $forminput->getfield('importe'));
						$ncaux->setProperty('UNIDADES',    sprintf("%.2f",$forminput->getfield('importe') / $forminput->getfield('cotizacion')));					
					}
					$ncaux->setProperty('MON_CTE',    $forminput->getfield('mon_cte'));	
					$ncaux->setProperty('N_COMP',     $v_nro_comp);	
					$ncaux->setProperty('T_COMP',     $v_tcomp);	
					$Std::Config::debugging_digikol->ShowOnDebug('nro_comp : ' . $v_nro_comp. ' <br>');
					
					if ( $ncaux->existeNotaCredito() )
					{
						$txt_errores.="<br>La nota de crédito ya existe en Tango<br>";
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del comprobante:<br><br>" . $txt_errores;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
					}else
					{	
						# Inicio el insert del comprobante
						if ( $error eq 'N' ){
							($v_ncomp_in_c , $result )= $ncaux->insert(); 
						}	
						if ( $result || $error eq 'Y') 
						{ 
							$txt_errores ="<br>La nota de credito no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
							$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
												. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
												"&vista=ctacte \">Click Aquí</a>";
						}else
						{	
							if ( $v_ncomp_in_c ) 
							{
								### Si es una nci utilizo el id creado y genero un archivo con los datos principales del comprobante
								# Grabo relacion codigo de barras con factura.
								$Std::Config::debugging_digikol->ShowOnDebug('Por grabar documentacion : ' . $id_imagen_ncis. ' <br>');
								my $desc_comprobante = "Nota de Crédito";
								if ( $tipo_comprobante eq 'NCI')
								{
									$documentoaux->setProperty('id_imagen',	$ncaux->getProperty('LEYENDA'));
									$documentoaux->setProperty('observaciones', 	'NCI AL PROVEEDOR' );
									$desc_comprobante = "Nota de Crédito Interna";
									
								} else {
									$documentoaux->setProperty('id_imagen',			$forminput->getfield('cod_barras'));
									$documentoaux->setProperty('observaciones', 	'N/C AL PROVEEDOR' );
								}	
									
								$documentoaux->setProperty('id_sucursal',		$id_sucursal_input);
								$documentoaux->setProperty('id_operacion', 	  	$operacionaux->getProperty('id_operacion') );
								$documentoaux->setProperty('tipo_imagen', 	  	'COMPROBANTE' );
								$documentoaux->setProperty('parada', 			0 );
								$documentoaux->setProperty('linea', 			0 );
								$documentoaux->setProperty('id_item', 			0 );
								$documentoaux->setProperty('t_comp',  			$ncaux->getProperty('T_COMP') );
								$documentoaux->setProperty('n_comp', 	 		$ncaux->getProperty('N_COMP'));
								$documentoaux->setProperty('cod_provee',		$ncaux->getProperty('COD_PROVEE') );
								$documentoaux->setProperty('usuario_attached', 	$usuario->getcampo('id_usuario'));
								$documentoaux->insert_imagen();
								### Creo la relación en la base de comprobantes
								if ( $tipo_comprobante eq 'NCI')
									{	$txt_errores = $ncaux->vinculoImagen();	}	
								if ( $txt_errores ) 
								{ 
									$txt_errores ="<br>El comprobante ha sido creado pero no se pudo vincular la imagen a la misma. <br>" ;
									$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
									$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
								} 
								else 
								{
								
									if ( $forminput->getfield('cb_aprobado'))
									{
										## verifico que sea un proveedor de autoaprobación
										##
										$ncaux->setProperty('MONEDA_AUT'		, 'C');
										$ncaux->setProperty('USUARIO_AUT'		, 'ISA');
										$ncaux->setProperty('USUARIO_MODIF'	, $usuario->getProperty('id_usuario'));
																	
										$txt_errores = $ncaux->aprobar(); 
								
										if ( $txt_errores )
										{
											$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">" . $desc_comprobante . " Creada ! 
															pero no pudo autorizarse. Revisar!!!. <br><br>" ;
											$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
														. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
														"&vista=ctacte \">Click Aquí</a>";
										} else 
										{
											$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">" . $desc_comprobante . " Creada ! <br><br>" ;
											$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
													. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
													"&vista=ctacte \">Click Aquí</a>";
										}
									} 
									else 
									{
												$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">" . $desc_comprobante . " Creada ! <br><br>" ;
												$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
													. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
													"&vista=ctacte \">Click Aquí</a>";
									}			
							} ## fin if no pudo vincularse la imagen
							
							}	### fin if tiene nro interno
						} ## fin if no hubo error en la inserción de la NC		
					}	## Fin if existe NC
				}	## Fin if que separa FACs de NCs.
 		
				$Std::Config::debugging_digikol->ShowOnDebug("Inserte la factura. Continuo....<br> ");
				$Std::Config::debugging_digikol->ShowOnDebug("Nro de comprobante : " . $v_ncomp_in_c . " <br> ");
				$Std::Config::debugging_digikol->ShowOnDebug("Result : " . $result . " <br> ");
				
				if ( $v_ncomp_in_c && !$result )
				{
				
					
					### Luego de que el comprobante fue creado en Tango si el comprobante vino de la web le cambio el estado. 
					if (  $forminput->getfield('h_id_comprobante') ) 
					{ 
						$comprobanteWebaux = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $forminput->getfield('h_id_comprobante'));
						$comprobanteWebaux->setentango();	

					}		
					## Se inserto un comprobante
					## Ahora si el checkbox de reclamo esta activado debo pedir la info que corresponde al motivo por el cual es reclamado.
					my $leyenda_moneda = "";
					
					$Std::Config::debugging_digikol->ShowOnDebug("CB_reclamos  : " . $forminput->getfield('cb_reclamo') . " <br> ");
					if ( $forminput->getfield('cb_reclamo') )
					{
						
						## Incorporo un form para poder incluir la información del reclamo.
						my $tempform = Std::Template->new();
						$tempform->setruta($Ope::Config::formaddreclamo);
						$tempform->setheaderhtml(0);
						my $hidden_html = "";
											
						if ( $v_tcomp eq 'FAC' or $v_tcomp eq 'N/D'  or $v_tcomp eq 'ND')
							{ $comprobante_aux = $facturaaux; }
						else	
							{ $comprobante_aux = $ncaux; }
							
						if ( !$comprobante_aux)
							{ $txt_errores = " No se cargo correctamente el comprobante, contactarse con el Administrador del sistema "; }
						
						$camposform->{'nro_ext_operacion'} 	= $comprobante_aux->getProperty('COD_CLASIF');
						$camposform->{'id_sucursal'}			= $comprobante_aux->getProperty('id_sucursal');
						$camposform->{'proveedor'}				= $proveedoraux->getProperty('descripcion');
						$camposform->{'t_comp'}					= $comprobante_aux->getProperty('T_COMP');
						$camposform->{'n_comp'}					= $comprobante_aux->getProperty('N_COMP');
						$camposform->{'fecha_emis'}			= $comprobante_aux->getProperty('FECHA_EMIS');
						if ( !$comprobante_aux->getProperty('MON_CTE'))
							{ $leyenda_moneda = 'DOLARES'; }
						else	
							{ $leyenda_moneda = 'PESOS'; }
				
						$camposform->{'mon_cte'}			= $leyenda_moneda;
						$camposform->{'importe'}				= $comprobante_aux->getProperty('UNIDADES');
						$camposform->{'id_usuario'}			= $usuario->getProperty('id_usuario');
						$camposform->{'tit_fecha_alta'}	= '';
						$camposform->{'fecha_alta'}			= '';
		
						my $v_combo_motivos						= Std::ComboTabla->new($conexionbd->conexion(),
																			'id_motivo', 'isa_motivos_reclamo where id_sucursal = '.$id_sucursal_input.' ' , 
																			'id_motivo' , 'motivo', '','','');
																			
						$camposform->{'id_motivo'}			= $v_combo_motivos->gethtml('Y');
						$camposform->{'motivo'}		= 'Motivo';
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','textarea');
						$campoaux->setproperty('name','descrip_motivo');
						$campoaux->setproperty('content','');
						my $atributos=undef;
						$atributos->{'cols'}='40';
						$campoaux->setproperty('atributos',$atributos);
						$camposform->{'descrip_motivo'} 	= $campoaux->gethtml();
						
						#==== Campo t_comp Oculto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','h_t_comp');
						$tag->setproperty('value', $comprobante_aux->getProperty('T_COMP'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$hidden_html.= ' ' . $tag->gethtml();
						
						#==== Campo n_comp Oculto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','h_n_comp');
						$tag->setproperty('value', $comprobante_aux->getProperty('N_COMP'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$hidden_html.= ' ' . $tag->gethtml();
						
						
						#==== Campo id_sucursal Oculto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','h_id_sucursal');
						$tag->setproperty('value', $comprobante_aux->getProperty('id_sucursal'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$hidden_html.= ' ' . $tag->gethtml();
						
						#==== Campo codprovee Oculto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','h_cod_provee');
						$tag->setproperty('value', $comprobante_aux->getProperty('COD_PROVEE'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$hidden_html.= ' ' . $tag->gethtml();
				
							
						#==== Campo id_operacion Oculto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','h_id_operacion');
						$tag->setproperty('value', $operacionaux->getProperty('id_operacion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$hidden_html.= ' ' . $tag->gethtml();
				
				
						$camposform->{'txt_errores'}	= $txt_errores;		
				
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','submit');
						$campoaux->setproperty('name','boton');
						$campoaux->setproperty('value','Grabar Reclamo');
						$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html ;
								
					
	
						$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=add_reclamo&id_sucursal=' 		. 
																							$comprobante_aux->getProperty('id_sucursal') 	.
																							'&tcomp=' 		. $comprobante_aux->getProperty('T_COMP') .
																							'&ncomp=' 		. $comprobante_aux->getProperty('N_COMP') .
																							'&cod_provee=' 	. $comprobante_aux->getProperty('COD_PROVEE');
						$tempform->setcampos($camposform);
						$pantalla = $tempform->parsear();
					
					}
			}
		} else {
			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $forminput->getfield('h_txt_errores') . "<br>" ;
								$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
										. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
										"&vista=ctacte \">Click Aquí</a>";
		}
	}	
	elsif ( $action eq "cargar_reclamo")
		{
			## Incorporo un form para poder incluir la información del reclamo.
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formaddreclamo);
			$tempform->setheaderhtml(0);
			my $hidden_html 	= "";
			my $leyenda_moneda 	= "";
			my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
			
										
			$Std::Config::debugging_digikol->ShowOnDebug('ACTION cargar_reclamo: comprobante --> ' . $tipo_comprobante  . ' <br>');
			
			if ( $tipo_comprobante eq 'FAC')
			{
				$comprobante_aux = Tango::Factura->new($conexionbd->conexion(), 	$id_sucursal_input,
																				$tipo_comprobante,
																				$n_comp_input,
																				$cod_provee_input);
			}else{
				$comprobante_aux = Tango::NC->new($conexionbd->conexion(), 		$id_sucursal_input,
																				$tipo_comprobante,
																				$n_comp_input,
																				$cod_provee_input);
			}
			$Std::Config::debugging_digikol->ShowOnDebug('ESTADO COMPROBANTE --> ' . $comprobante_aux->getProperty('ESTADO')  . ' <br>');
			if ( !$comprobante_aux)
				{ $txt_errores = " No se cargo correctamente el comprobante, contactarse con el Administrador del sistema "; }
			
			if ( $comprobante_aux->getProperty('ESTADO') ne 'CTA' && $comprobante_aux->getProperty('ESTADO') ne 'PEN')
				## Es unn comprobante imputado o cancelado
				{ $txt_errores = " El comprobante está imputado o cancelado. No puede cargarse un reclamo."; }
			
			if ($txt_errores)
			{
				$pantalla = "<span class=\"" 	. $Std::Theme::EstiloTextoNormal . "\">Error al cargar el reclamo: " 
												. $txt_errores . ". <br><br> Comunicarse con el Administrador.  <br>" ;
				
			}else{
				
				$proveedoraux->getDatosFromCod( $id_sucursal_input, 	 $comprobante_aux->getProperty('COD_PROVEE'));
				$operacionaux->getIdfromNroExterno(	$comprobante_aux->getProperty('COD_CLASIF'));		
				$camposform->{'nro_ext_operacion'} 		= $comprobante_aux->getProperty('COD_CLASIF');
				$camposform->{'id_sucursal'}			= $comprobante_aux->getProperty('nombre_sucursal');
				$camposform->{'proveedor'}				= $proveedoraux->getProperty('descripcion');
				$camposform->{'t_comp'}					= $comprobante_aux->getProperty('T_COMP');
				$camposform->{'n_comp'}					= $comprobante_aux->getProperty('N_COMP');
				$camposform->{'fecha_emis'}				= $comprobante_aux->getProperty('FECHA_EMIS');
				$camposform->{'id_usuario'}				= $usuario->getProperty('id_usuario');
				$camposform->{'tit_fecha_alta'}			= '';
				$camposform->{'fecha_alta'}				= '';
				
				if ( !$comprobante_aux->getProperty('MON_CTE'))
					{ $leyenda_moneda = 'DOLARES'; }
				else	
					{ $leyenda_moneda = 'PESOS'; }
				
				$camposform->{'mon_cte'}				= $leyenda_moneda;
				$camposform->{'importe'}				= $comprobante_aux->getProperty('UNIDADES');
				$camposform->{'motivo'}		= '';
				$camposform->{'id_motivo'}	= '';
				
				my $desreclama;

				if ( $param->getparam("desreclamar") ne '1'){
				
					$camposform->{'motivo'}		= 'Motivo';

					my $v_combo_motivos						= Std::ComboTabla->new($conexionbd->conexion(),
																		'id_motivo', 'isa_motivos_reclamo where id_sucursal = '.$id_sucursal_input.' ' , 
																		'id_motivo' , 'motivo', '','','');
					
					$camposform->{'id_motivo'}				= $v_combo_motivos->gethtml('Y');
					
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','submit');
					$campoaux->setproperty('name','boton');
					$campoaux->setproperty('value','Grabar Reclamo');
					$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html ;
				}else{
					
					$desreclama = '&desreclama=1';
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','submit');
					$campoaux->setproperty('name','boton');
					$campoaux->setproperty('value','Quitar Reclamo');
					$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html ;
				}							
						
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','textarea');
				$campoaux->setproperty('name','descrip_motivo');
				$campoaux->setproperty('content','');
				my $atributos=undef;
				$atributos->{'cols'}='40';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'descrip_motivo'} 	= $campoaux->gethtml();
						
				#==== Campo t_comp Oculto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_t_comp');
				$tag->setproperty('value', $comprobante_aux->getProperty('T_COMP'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$hidden_html.= ' ' . $tag->gethtml();
						
				#==== Campo n_comp Oculto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_n_comp');
				$tag->setproperty('value', $comprobante_aux->getProperty('N_COMP'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$hidden_html.= ' ' . $tag->gethtml();
						
						
				#==== Campo id_sucursal Oculto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_id_sucursal');
				$tag->setproperty('value', $comprobante_aux->getProperty('id_sucursal'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$hidden_html.= ' ' . $tag->gethtml();
				
				#==== Campo codprovee Oculto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_cod_provee');
				$tag->setproperty('value', $comprobante_aux->getProperty('COD_PROVEE'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$hidden_html.= ' ' . $tag->gethtml();
				
				#==== Campo id_operacion Oculto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_id_operacion');
				$tag->setproperty('value', $operacionaux->getProperty('id_operacion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$hidden_html.= ' ' . $tag->gethtml();
							
						
				$camposform->{'txt_errores'}	= $txt_errores;		
				
				# my $campoaux = Std::HTMLObject->new();	
				# $campoaux->setproperty('tipo','submit');
				# $campoaux->setproperty('name','boton');
				# $campoaux->setproperty('value','Grabar Reclamo');
				# $camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html ;
								
					
					
				$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=add_reclamo&id_sucursal=' 		. 
																						$comprobante_aux->getProperty('id_sucursal') 	.
																						'&tcomp=' 		. $comprobante_aux->getProperty('T_COMP') .$desreclama.
																						'&ncomp=' 		. $comprobante_aux->getProperty('N_COMP') .
																						'&cod_provee=' 	. $comprobante_aux->getProperty('COD_PROVEE');
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
		}
	}	
	elsif ( $action eq "desreclamar_masivo")
		{

			## Incorporo un form para poder incluir la información del reclamo.
			
			my $comps_paraop =  $forminput->getfield('selectcomp');
			
			my $x_registro = -1;
			
			my $listado_html;
			
			my $comprobantes;
			
			
		my $tabla .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
		$tabla .= "<tr>\n";
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_t_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Tipo Comp');
		my $atributos=undef;
		$atributos->{'size'}='600';
		$atributos->{'maxlength'}='600';
		$tag->setproperty('atributos',$atributos);
		$tabla.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','N Comp');
		my $atributos=undef;
		$atributos->{'size'}='600';
		$atributos->{'maxlength'}='600';
		$tag->setproperty('atributos',$atributos);
		$tabla.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nombre_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$atributos->{'size'}='600';
		$atributos->{'maxlength'}='600';
		$tag->setproperty('atributos',$atributos);
		$tabla.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ope');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación');
		my $atributos=undef;
		$atributos->{'size'}='600';
		$atributos->{'maxlength'}='600';
		$tag->setproperty('atributos',$atributos);
		$tabla.=$tag->gethtml();
		
		$tabla .= "</tr>\n";

			
			my $x = 0;
			foreach $x_registro (split(',', $comps_paraop)) {
				$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
				
				if ($x > 0){
					$comprobantes .= ' - ';
					
				}
				
				$comprobantes .= $forminput->getfield('hid_t_comp_' . $x_registro.'').'.'.$forminput->getfield('hid_n_comp_' . $x_registro.'');
				
				$tabla .= "<tr>\n";

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','t_tomp');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$forminput->getfield('hid_t_comp_' . $x_registro.''));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$tabla.=$tag->gethtml();	
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','n_comp');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$forminput->getfield('hid_n_comp_' . $x_registro.''));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$tabla.=$tag->gethtml();	
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','proveedor');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$forminput->getfield('hid_nombre_provee_' . $x_registro.'').' ('.$forminput->getfield('hid_cod_provee_' . $x_registro.'').')');
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$tabla.=$tag->gethtml();	
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','operacion');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$forminput->getfield('hid_cod_sector_' . $x_registro.''));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$tabla.=$tag->gethtml();	
				

				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_t_comp_' . $x_registro);
				$tag->setproperty('value', $forminput->getfield('hid_t_comp_' . $x_registro));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "      " . $tag->gethtml() . "\n" ;
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_n_comp_' . $x_registro);
				$tag->setproperty('value', $forminput->getfield('hid_n_comp_' . $x_registro));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "      " . $tag->gethtml() . "\n" ;
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_provee_' . $x_registro);
				$tag->setproperty('value', $forminput->getfield('hid_cod_provee_' . $x_registro));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "      " . $tag->gethtml() . "\n" ;

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_nro_ope_' . $x_registro);
				$tag->setproperty('value', $forminput->getfield('hid_cod_sector_' . $x_registro));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "      " . $tag->gethtml() . "\n" ;
				
				$x++;
			}
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','selectcomp');
			$tag->setproperty('value', $forminput->getfield('selectcomp'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "      " . $tag->gethtml() . "\n" ;
			
			$camposform->{'campos_hidden'} = $listado_html;
			$camposform->{'comprobantes'} = $comprobantes;
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formaddreclamomasivo);
			$tempform->setheaderhtml(0);
			my $hidden_html 	= "";
			my $leyenda_moneda 	= "";
			my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
			
										
			my $desreclama;

					
			$desreclama = '&desreclama=1';
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Quitar Reclamos');
			$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $hidden_html ;
			
						
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','descrip_motivo');
			$campoaux->setproperty('content','');
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'descrip_motivo'} 	= $campoaux->gethtml();
						

							
						
			$camposform->{'txt_errores'}	= $txt_errores;		
				
			$tabla .= "</table>\n";
			
			$camposform->{'tabla'} = $tabla;

								
					
					
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=quitar_reclamo_masivo&id_sucursal='.$id_sucursal_input.'';
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}
		elsif ( $action eq "quitar_reclamo_masivo")
		{
			
			
			my $comps_paraop =  $forminput->getfield('selectcomp');
			
			my $x_registro = -1;
			
			my $listado_html;
			
			my $comprobantes;
			
			my $result;
			
			foreach $x_registro (split(',', $comps_paraop)) {
				
				my $reclamoaux = Crm::Reclamo->new($conexionbd->conexion());
				
				$reclamoaux->setProperty('id_sucursal'		, $id_sucursal_input);
				$reclamoaux->setProperty('cod_provee'		, $forminput->getfield('hid_cod_provee_' . $x_registro));
				$reclamoaux->setProperty('t_comp'			, $forminput->getfield('hid_t_comp_' . $x_registro));
				$reclamoaux->setProperty('n_comp'			, $forminput->getfield('hid_n_comp_' . $x_registro));
				$reclamoaux->setProperty('nro_operacion'	, $forminput->getfield('hid_nro_ope_' . $x_registro));
				$reclamoaux->setProperty('id_usuario'		, $usuario->getProperty('id_usuario'));
				$reclamoaux->setProperty('id_motivo'		, 0);
				$reclamoaux->setProperty('descripcion'		, $forminput->getfield('descrip_motivo'));

	
				my $query	= Std::Query->new($reclamoaux->{'CONEXION'});		
				$query->inittran(); 					
				
				$result = $reclamoaux->quitarReclamo();
				
				if ($result)
				{
					$query->rollbacktran(); 
					
				}else{
					##$panta
					$query->committran(); 
					
				}
				
			}
			
			if ($result)
				{
					$pantalla .= "<span class=\"" 	. $Std::Theme::EstiloTextoNormal . "\"><br><br>Error al cancelar el reclamo: " 
													. $result . ". <br><br> Comunicarse con el Administrador.  <br>" ;
				
				}else{
					$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br><br>Reclamos cancelados. <br><br>" ;
						$pantalla .= "<input type=\"button\" onclick=\"javascript:history.go(-3);\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
					}
					##$panta
	} elsif ( $action eq "quitar_reclamo")
		{
			###my $conexionbdRemCRM = Std::BD->conectoRemotoCRM(); 
			my $reclamoaux = Crm::Reclamo->new($conexionbd->conexion());

			$reclamoaux->setProperty('id_sucursal'		, $id_sucursal_input);
			$reclamoaux->setProperty('cod_provee'		, $cod_provee_input);
			$reclamoaux->setProperty('t_comp'			, $tipo_comprobante);
			$reclamoaux->setProperty('n_comp'			, $n_comp_input);
			$reclamoaux->setProperty('nro_operacion'	, $nro_operacion_input);
			$reclamoaux->setProperty('id_usuario'		, $usuario->getProperty('id_usuario'));

			my $query	= Std::Query->new($reclamoaux->{'CONEXION'});		
			$query->inittran(); 					
			
			my $result = $reclamoaux->quitarReclamo();
			
			if ($result)
			{
				$pantalla .= "<span class=\"" 	. $Std::Theme::EstiloTextoNormal . "\"><br><br>Error al cancelar el reclamo: " 
												. $result . ". <br><br> Comunicarse con el Administrador.  <br>" ;
				$query->rollbacktran(); 
				
			}else{
				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br><br>Reclamo cancelado. <br><br>" ;
				if ($param->getparam("programa") eq 'aprobaciones'){
					$pantalla .= "<input type=\"button\" onclick=\"javascript:history.go(-2);\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				}else{
					$pantalla .= "<input type=\"button\" onclick=\"location.replace(document.referrer);\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				}
				##$panta
				$query->committran(); 
				
			}		

		}	
	elsif ($action eq "add_reclamo")
		{
		
													   
			my $reclamoaux = Crm::Reclamo->new($conexionbd->conexion());

			
			if ( $tipo_comprobante eq 'FAC')
			{
				$comprobante_aux = Tango::Factura->new($conexionbd->conexion(), 	$id_sucursal_input,
																				$tipo_comprobante,
																				$n_comp_input,
																				$cod_provee_input);
			}elsif ( $tipo_comprobante eq 'N/D'){
				$comprobante_aux = Tango::ND->new($conexionbd->conexion(), 	$id_sucursal_input,
																				$tipo_comprobante,
																				$n_comp_input,
																				$cod_provee_input);
			}else{
				$comprobante_aux = Tango::NC->new($conexionbd->conexion(), 		$id_sucursal_input,
																				$tipo_comprobante,
																				$n_comp_input,
																				$cod_provee_input);
			}
			
			
			$reclamoaux->setProperty('nro_operacion', $comprobante_aux->getProperty('COD_CLASIF'));
			$reclamoaux->setProperty('id_sucursal'		, $comprobante_aux->getProperty('id_sucursal'));
			$reclamoaux->setProperty('cod_provee'		, $comprobante_aux->getProperty('COD_PROVEE'));
			$reclamoaux->setProperty('t_comp'			, $comprobante_aux->getProperty('T_COMP'));
			$reclamoaux->setProperty('n_comp'			, $comprobante_aux->getProperty('N_COMP'));
																						 
																					   
																					 
			$reclamoaux->setProperty('id_motivo'		, $forminput->getfield('id_motivo'));
			$reclamoaux->setProperty('descripcion'	, $forminput->getfield('descrip_motivo'));
			$reclamoaux->setProperty('id_usuario'		, $usuario->getProperty('id_usuario'));
			
			my $result;
			
			if ($param->getparam("desreclama") eq '1'){

				my $result = $reclamoaux->quitarReclamo();

			}else{
			
				my $result = $reclamoaux->insertReclamo();
			
			}
			if ($result)
			{
				$pantalla = "<span class=\"" 	. $Std::Theme::EstiloTextoNormal . "\">Error al cargar el reclamo: " 
												. $result . ". <br><br> Comunicarse con el Administrador.  <br>" ;
				
			}else{
				if ($param->getparam("desreclama") eq '1'){
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Reclamo Cancelado.  <br><br>" ;
				}else{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Reclamo Generado.  <br><br>" ;
				}
					
				if ($param->getparam("id_operacion")){
					$pantalla .= "<br><br>Comprobante generado.";
					$pantalla .= "<br><br>Para volver a la pantalla de la operaci&oacute;n <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $param->getparam("id_operacion") . " \">Click Aquí</a>";

				}else{
					$pantalla .= "<br><br>Para volver a la pantalla de aprobaciones <a href=\"" . $Ope::Config::cgiaprobaciones . " \">Click Aquí</a>";
				}
			}

																								
        }
	elsif ($action eq "view")
		{			
		    my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::formadddocumentos);
			$tempform->setheaderhtml(0);
			
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
			$documentoaux->setProperty('id_sucursal', $operacionaux->getProperty('id_sucursal'));
			$documentoaux->setProperty('id_operacion', $operacionaux->getProperty('id_operacion'));
			$documentoaux->setProperty('tipo_imagen', $tipo_imagen);
			
			&muestroInfoCabecera( \$camposform, $operacionaux );
			
			$Std::Config::debugging_digikol->ShowOnDebug('html:' . $tipo_imagen  . ' <br>');
			
			if ( $tipo_imagen eq 'PUERTO' ){
				my $rec_parada	= $operacionaux->GetDatosParada($action, $id_parada_input);	
				$documentoaux->setProperty('parada', $id_parada_input);
				
				$camposform->{'tit_parada'} 		= " Puerto: ";
				$camposform->{'parada'} 			= $rec_parada->{'desc_puerto'};
			}else{
				$camposform->{'tit_parada'} 		= "";
				$camposform->{'parada'} 			= "";
			}	
			($camposform->{'tabla_documentos'}, $validaciones) 	= $documentoaux->GetTablaDocumentos();
			
			##my $campoaux = Std::HTMLObject->new();	
			##$campoaux->setproperty('tipo','text');
			##$campoaux->setproperty('name','id_imagen');
			##$campoaux->setproperty('value','');
			##my $atributos=undef;
			##$atributos->{'size'}='13';
			##$atributos->{'maxlength'}='13';
			##$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','uppercase');
			##$campoaux->setproperty('nulos','N');
			##$validaciones.= $campoaux->getvalidacionsubmit();
			##$camposform->{'id_imagen'}	= $campoaux->gethtml();
			
			#==== Campo Observaciones
			my $observaciones=$forminput->getfield('observaciones');
			$observaciones =~ s/<br>/\n/ig;
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content','');
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;		
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar nuevo documento');
			my $url = $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_input;
			
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.location.href='$url'\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
			
		
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=agregar_doc&id=' . $id_operacion_input . '&parada='
											. $id_parada_input . '&timg=' . $tipo_imagen;
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg;

				$pantalla .= $script_msg;
			}
		
		 		
		}
		elsif ($action eq "agregar_doc")
		{			
		    
		    my $result  		= "";
			my $error   		= 'N';	
			
			my $txt_errores		= "";
			
			my $id_imagen; 
			
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
			$documentoaux->setProperty('id_sucursal', $operacionaux->getProperty('id_sucursal'));
			$documentoaux->setProperty('id_operacion', $operacionaux->getProperty('id_operacion'));
			$documentoaux->setProperty('tipo_imagen', $tipo_imagen);
			
			
			my $upload_filehandle = $query->upload("archivo_comprobante");
			my ($ext) = $upload_filehandle =~ /(\.[^.]+)$/;
			my $ext_sin_punto = substr($ext, 1);  # Elimina el primer carácter (el punto)

			if ( !$upload_filehandle ){
				$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>No se subió archivo. Por favor cargar. " ;
			}
			
			##elsif($ext ne '.pdf'){
			##	$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>La extensión del archivo debe ser pdf. " ;
			##}
			
			if (!$txt_errores){

				my $query1	= Std::Query->new(($conexionbd->conexion()));
				my $queryst	= " SELECT NEXT VALUE FOR  isa_comprobantes.dbo.ID_IMAGEN_ESCANEADA AS nro_imagen_next " ;
				my $nro_imagen_next_rec      = $query1->queryrecord($queryst);
				my $nro_imagen_next = $nro_imagen_next_rec->{'nro_imagen_next'};
				if (!$nro_imagen_next ) 
					{ 
						$txt_errores = " No se puede obtener nro de imagen. Comunicarse con el administrador. ";
				} else 
				{
						$id_imagen = 'D' . $nro_imagen_next;
						my $new_path = $documentoaux->getImgRoute($id_imagen);
						my $archivo = $Ope::Config::dirimagenes_ar . "/" . $new_path.$id_imagen . "." . $ext_sin_punto ;
						
						
						if ( -e $archivo )
						{
							$txt_errores = " La imagen ya existe el sistema. Comunicarse con el administrador  !!!. ";
						} else 
						{
	
							open (OUTFILE, "> " . $archivo);
							binmode(OUTFILE);	
							while (my $bytesread = read($upload_filehandle, my $buffer, 1024))
								{print OUTFILE $buffer;}
							close (OUTFILE);
							
							# grabo comprobante en la base
							$documentoaux->setProperty('id_imagen', $id_imagen);
							
							
							if ($txt_errores)
							{
								$txt_errores = " El comprobante no pudo cargarse . Comunicarse con el administrador  !!!. ";
							} 
							
						} ### else if hay imagen.
				} # else se pudo tomar nro.		
				
	
				if ( $tipo_imagen eq 'PUERTO' ){
					$documentoaux->setProperty('parada', $id_parada_input);
				}else{
					$documentoaux->setProperty('parada', 0);
				}	
				$documentoaux->setProperty('id_imagen', 	$id_imagen);
				$documentoaux->setProperty('observaciones', $query->param('observaciones'));
				$documentoaux->setProperty('usuario_attached', $usuario->getcampo('id_usuario'));
			
			}
			# Verifico haber que la imagen ya no haya sido grabada.	
			if ( $documentoaux->existeImagen() or $txt_errores)
			{
				if ($id_imagen){
					$txt_errores .="<br>La Imagen ya fue cargada<br>";
				}
				
				my $dialogMessage = $txt_errores; 
				$dialogMessage =~ s/"/\\"/g;
				my $script = $Std::Config::script_dialog_redirect;
				$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; # Asegúrate de que el marcador de posición se reemplace correctamente
				$pantalla .= $script;
				
				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del documento:<br><br>" . $txt_errores;
				$pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}else{	
					# Inicio el insert del comprobante
					$result = $documentoaux->insert_imagen(); 
					if ( $result ) { 
						$txt_errores .="<br>La Imagen no pudo ser creada por los siguientes errores<br>"  ;
						$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";

						
					}else{	
						
						my $dialogMessage = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">Imagen adjunta!<br></span>"; 
						$dialogMessage =~ s/"/\\"/g;
						my $script = $Std::Config::script_dialog_redirect;
						$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; # Asegúrate de que el marcador de posición se reemplace correctamente
						$pantalla .= $script;
												
						$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Imagen Adjunta! <br><br>" ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
						
					}	
			}
			
				
		}


		else
		{ $pantalla = "Acción Inválida";}
	
	 #===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Carga de Comprobantes');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();
    
  return 1;
}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
  }

sub calculoImporteRenglonesFac { 

	my $forminput	= shift;
	my $facturaaux	= shift;

	my $importe_renglon	= 0.0;
	my $v_cantrenglones = $forminput->getfield('h_cantrenglones');
    $Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : Cantidad de renglones ' .  $v_cantrenglones .  " <br>");
    for ( my $x_registro=0; $x_registro< $v_cantrenglones; $x_registro++ ) {
			
		$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro importe ' .  $forminput->getfield('importe_fact_' . $x_registro) .  " <br>");
		$importe_renglon = $importe_renglon + $forminput->getfield('importe_fact_' . $x_registro);
		
		my $ocaux = Tango::OC->new($conexionbd->conexion(),$facturaaux->getProperty('id_sucursal'), $forminput->getfield('h_n_orden_co_' . $x_registro) );
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : Sucursal 	-->' .  $facturaaux->getProperty('id_sucursal') . '<----');
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : Articulo 	-->' .  $forminput->getfield('h_cod_articu_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : OC 		-->' .  $forminput->getfield('h_n_orden_co_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : Renglon OC--> '.  $forminput->getfield('h_n_rengl_oc_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi --> CalculoImporteRenglonesFac : TALONARIO -->' .  $ocaux->getProperty('TALONARIO') .  " <br>");
		
		if ( $forminput->getfield('importe_fact_' . $x_registro) ){
			$facturaaux->addLine(
								$forminput->getfield('h_cod_articu_' . $x_registro) 	# $cod_articu
							, $forminput->getfield('importe_fact_' . $x_registro) 	# $importe
							, $forminput->getfield('h_n_orden_co_' . $x_registro)	# $oc_nro
							, $forminput->getfield('h_n_rengl_oc_' . $x_registro)	# $oc_rengl
							, $ocaux->getProperty('TALONARIO') 						# Talonario OC
							)
		}					
	}
		
	$Std::Config::debugging_digikol->ShowOnDebug('Importe total reglones en funcion (' .  $importe_renglon .  ") <br>");
	return ($importe_renglon, $facturaaux);
}	

            
			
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

sub existenComprobantes {
	my $conexiondb		= shift; 
	my $cod_provee		= shift;
	my $id_operacion	= shift;
	
	#### devuelvo un valor booleano si existen comprobantes revisados para este proveedor y operacion.
	my $query      = Std::Query->new( $conexiondb );
	my $queryst="";
	$queryst.=" 
				SELECT 'Y' existen
					FROM isa_comprobantes.dbo.cmp_comprobantes_web 
					WHERE 	cod_estado  = 'PR'
						AND operacion 	= " . $id_operacion . "
						AND cod_provee 	= '" . $cod_provee . "' 
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes: existenComprobantes -> ' 
							. $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);
	if ( $query_rec->{'existen'})
		{ return 1;} 
	else 
		{ return 0; }
		

}
sub quitarCompdeIVAComp 
{
	my $conexiondb		= shift; 
	my $id_sucursal		= shift;
	my $cod_provee		= shift;
	my $letra_comp		= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes: quitarCompdeIVAComp: LETRA -> ' . $letra_comp . '<br>');
	
	if ( $letra_comp eq 'E' or $letra_comp eq 'R' or $letra_comp eq 'X' or $letra_comp eq 'L') 
		{	return 1 ; }
	if ( ($id_sucursal == 1) && ($cod_provee eq $Tango::Config::proveedor_isa) )
		{	return 1 ; }
	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes: quitarCompdeIVAComp: sigo en carrera <br>');	
		
	#### devuelvo un valor booleano si existen comprobantes revisados para este proveedor y operacion.
	my $query      = Std::Query->new( $conexiondb );
	my $queryst="";
	$queryst.=" 
				SELECT 'Y' existen
					FROM isa_prov_exentos_iva_cpa 
					WHERE 	letra_comp  = '" . $letra_comp . "'
						AND cod_provee 	= '" . $cod_provee . "' 
						AND id_sucursal	= " . $id_sucursal ; 
			  

	$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes: quitarCompdeIVAComp -> ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);
	if ( $query_rec->{'existen'})
		{ return 1;} 
	else 
		{ return 0; }
		

}

sub muestroInfoCabecera {

	my $camposform			= shift;
	my $operacionaux		= shift;
	my $proveedoraux		= shift;
	my $sucursalaux			= shift;
	my $id_parada_input		= shift;
	my $id_linea_input		= shift;
	my $rec_linea_item		= shift;
	my $tipo_comprobante	= shift;
	my $action				= shift;
		
	# Cargo la operacion actual		
	$$camposform->{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
	# Cargo información buque
	my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacionaux->getProperty('id_buque'));
			
	### Seteo imagen para el boton de Ayuda de Buques
	my $tagimghelp	= Std::HTMLObject->new();	
	$tagimghelp->setproperty('tipo','img');
	$tagimghelp->setproperty('name','img_help');
	$tagimghelp->setproperty('alt','Ver más información del Buque');
	my $atributos=undef;
	$atributos->{'height'}='20';
	$atributos->{'border'}='0';
	$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
	$tagimghelp->setproperty('atributos',$atributos);

	my $linktag = Std::HTMLObject->new();	
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkinfobuque');
	$linktag->setproperty('href', "javascript:AbroPopupViewEntidad('buques','" . $operacionaux->getProperty('id_buque') . "');");
	$linktag->setproperty('content',$tagimghelp->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	$$camposform->{'buque'}	= $obj_buque->getProperty('nombre') . " - Coeficiente Fiscal: " . $obj_buque->getProperty('coeficiente_fiscal') . " " . $linktag->gethtml();;
		
	$Std::Config::debugging_digikol->ShowOnDebug("Por mostrar cliente.... <br>");	
	# Cargo Cliente
	my $obj_cliente 			= Ope::Cliente->new($conexionbd->conexion(), $id_sucursal_input,
									$operacionaux->getProperty('id_cliente'));
	$$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
	# Cargo Status operacion
	$$camposform->{'desc_estado_actual'}	= $operacionaux->getProperty('desc_estado_actual') . " (" . $operacionaux->getProperty('fecha_estado_actual') . ")";
	
	if ( $tipo_comprobante eq 'FAC' or $tipo_comprobante eq 'ND')
	{
			#Obtengo los datos de la parada.
			my $rec_parada			= $operacionaux->GetDatosParada($action, $id_parada_input);	
			$$camposform->{'puerto'} = $rec_parada->{'desc_puerto'};
			#Cargo item, proveedor y sucursal
			
			$$camposform->{'id_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
			$$camposform->{'proveedor'} 	= $proveedoraux->getProperty('descripcion');
					
			if ( $action ne 'select_comp')
			{
				my $articulo_aux		= Ope::Articulo->new($conexionbd->conexion(),
										$id_sucursal_input, $rec_linea_item->{'id_item'});
				$$camposform->{'item'} 	= $articulo_aux->getProperty('descripcion') . " (" . $rec_linea_item->{'id_item'} . ")";
					
				#Cargo OC y Renglon
				$$camposform->{'oc'} 		= $rec_linea_item->{'id_oc_tango'};
				$$camposform->{'renglon_oc'} = $rec_linea_item->{'id_linea_oc_tango'};
			}
			
	}
	else {
	
		if ( $action eq 'select_comp')
		{
			$$camposform->{'id_sucursal'} 	= $sucursalaux->getProperty('nombre_sucursal');
			$$camposform->{'proveedor'} 	= $proveedoraux->getProperty('descripcion');
		}
	
	}
	return;
}

sub cargoComprobante {

	
	my $comprobanteweb_aux		= shift;
	my $camposform				= shift;
	
	
	my $hidden_html = "";
	my $txt_errores = "";
	my $validaciones = "";
	
	#==== Nro de  comprobante
	$$camposform->{'n_comp'}	= $comprobanteweb_aux->getProperty('nro_comprobante');
	my $fechaaux 				= Std::Fecha->new( $comprobanteweb_aux->getProperty('fecha_emision'),"%Y-%m-%d");
		
	#==== Fecha de Emisión del comprobante
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','text');
	$campoaux->setproperty('name','fecha_emis');
	$campoaux->setproperty('value', $fechaaux->getFecha());
	my $atributos=undef;
	$atributos->{'size'}='12';
	$atributos->{'maxlength'}='10';
	$campoaux->setproperty('atributos',$atributos);
	$campoaux->setproperty('validacion','fecha');
	$campoaux->setproperty('helper','calendario');
	$campoaux->setproperty('nulos','S');
	$validaciones.= $campoaux->getvalidacionsubmit();
	$$camposform->{'fecha_emis'}	= $campoaux->gethtml();
	
	my $v_combo_tipo_mon = "";
				
	# Tipo de moneda
	if ( $comprobanteweb_aux->getProperty('id_moneda') eq 2)
	{ 	
		$v_combo_tipo_mon		= &armoComboTipoMoneda('mon_cte',0, $id_sucursal_input);
	} else {
		$v_combo_tipo_mon		= &armoComboTipoMoneda('mon_cte',1, $id_sucursal_input);
	} 		
	$$camposform->{'mon_cte'} 	= $v_combo_tipo_mon->gethtml();
				
	# cod_comp
	my $v_combo_cod_comp		= &armoComboCodcomp('cod_comp',$comprobanteweb_aux->getProperty('id_tipo_comp_afip'), '', $id_sucursal_input);	
	$$camposform->{'cod_comp'} 	= $v_combo_cod_comp->gethtml();		   
	if ( $id_sucursal_input == 1 or  $id_sucursal_input == 7 or  $id_sucursal_input == 10)
	{
		#==== Campo de Cotización
		my $numero = Std::Numero->new($comprobanteweb_aux->getProperty('cotizacion'));
		my $content	= $numero->FormatoNumero('NUMERO',3);

		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','cotizacion');
		$campoaux->setproperty('value',$content);
		my $atributos=undef;
		$atributos->{'size'}='10';
		$atributos->{'maxlength'}='8';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','N');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$$camposform->{'cotizacion'} 	= $campoaux->gethtml();
	} else 
	{
		#==== Campo de Cotización
		my $numero = Std::Numero->new(1);
		my $content	= $numero->FormatoNumero('NUMERO');

		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','cotizacion');
		$campoaux->setproperty('value',$content);
		my $atributos=undef;
		$atributos->{'size'}='10';
		$atributos->{'maxlength'}='8';
		$atributos->{'readonly'}='enable';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','N');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$$camposform->{'cotizacion'} 	= $campoaux->gethtml();
	}	
							
	#==== Importe
	### Calculo importe total 
	my $total_impuestos = $comprobanteweb_aux->getImpuestosTotal(); 
	my $imp_total = $comprobanteweb_aux->getProperty('importe_total');
	my $numero = Std::Numero->new($imp_total);
	my $content	= $numero->FormatoNumero('NUMERO');
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','text');
	$campoaux->setproperty('name','importe');
	$campoaux->setproperty('value',$content);
	my $atributos=undef;
	$atributos->{'size'}='13';
	$atributos->{'maxlength'}='13';
	$campoaux->setproperty('atributos',$atributos);
	$campoaux->setproperty('validacion','decimal');
	$campoaux->setproperty('nulos','N');
	$validaciones.= $campoaux->getvalidacionsubmit();
	$$camposform->{'importe'}	= $campoaux->gethtml();
				
	
	$$camposform->{'cod_barras'}	= $Cmp::Config::prefijo_img_web . $comprobanteweb_aux->getProperty('id_comprobante');
	
	$$camposform->{'tit_perc_ib'} 	= '';
	$$camposform->{'tit_perc_iva'} 	= '';
					
	$$camposform->{'tit_imp_ib'} 	= '';
	$$camposform->{'tit_imp_piva'} 	= '';
					
	$$camposform->{'cod_cuenta_ib'} 		= '';
	$$camposform->{'importe_ib'}			= '';
	$$camposform->{'cod_cuenta_iva'} 		= '';
	$$camposform->{'importe_iva_perc'}		= '';
					
	$$camposform->{'tit_perc_ib2'} 	= '';
	$$camposform->{'tit_imp_ib2'} 	= '';
	$$camposform->{'cod_cuenta_ib2'} 		= '';
	$$camposform->{'importe_ib2'}			= '';
					
	$$camposform->{'tit_perc_ib3'} 	= '';
	$$camposform->{'tit_imp_ib3'} 	= '';
	$$camposform->{'cod_cuenta_ib3'} 		= '';
	$$camposform->{'importe_ib3'}			= '';
	
	$$camposform->{'tit_perc_gcia'} 		= '';
	$$camposform->{'tit_imp_perc_gcia'} 	= '';
	$$camposform->{'cod_cuenta_perc_gcia'} 	= '';
	$$camposform->{'importe_perc_gcia'}		= '';
					
		
	my $indice = "";
	(my $arregloPIBB, my $cantPIBB ) = $comprobanteweb_aux->getDatosPerIBB();
		
	if ( $cantPIBB > 3 ) 
	{
		return (" No se puede ingresar el comprobante. Tiene más de tres percepciones", "");
	}	
	for (my $i=0; $i<3; $i++)
	{
			
		my $campoIB 	= "cod_cuenta_ib";
		my $importeIB 	= "importe_ib";
		my $tit_perc_ib	= "tit_perc_ib";
		my $tit_imp_ib	= "tit_imp_ib";	
			
		$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes.cgi -->CAMPO IB  : ' . $campoIB.$indice . ' <br>');	
			
		if ( $cantPIBB )
		{ 
			$$camposform->{$tit_perc_ib.$indice} 	= 'Percepción IB:';
			$$camposform->{$tit_imp_ib.$indice} 	= 'Importe:';
			my $v_combo_importe					= $facturaaux->getCuentaComprasIB($campoIB.$indice,	$arregloPIBB->[$i]{'cod_tango'});
			$$camposform->{$campoIB.$indice}	= $v_combo_importe->gethtml();
			$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -->IB selected : ' . $arregloPIBB->[$i]{'cod_tango'} . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('ope_cargarcomprobantes -->importe  : ' 	. $arregloPIBB->[$i]{'importe'} . ' <br>');				
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name', $importeIB.$indice);
			$campoaux->setproperty('value', $arregloPIBB->[$i]{'importe'});
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$$camposform->{$importeIB.$indice}	= $campoaux->gethtml();
				
			$cantPIBB--;
		}
		$indice = 2 + $i;
	}	

	(my $arregloPIVA, my $cantPIVA ) = $comprobanteweb_aux->getDatosPIVA();
		
	if ( $cantPIVA > 1 ) 
	{
		return (" No se puede ingresar el comprobante. Tiene más de una percecpcion de IVA", "");
	}			
		
	if ( $cantPIVA )
	{
		$$camposform->{'tit_perc_iva'} 	= 'Percepción I.V.A:';
		$$camposform->{'tit_imp_piva'} 	= 'Importe:';
			
		$Std::Config::debugging_digikol->ShowOnDebug('Codigo de IVA elegido  :  -> ' . $arregloPIVA->[0]{'cod_tango'} . "<br> ");	
			
		#==== Importe del impuesto Perc IVA	
		my $v_combo_importe				 = $facturaaux->getCuentaCompras('cod_cuenta_iva', 'IVA', $arregloPIVA->[0]{'cod_tango'});
		$$camposform->{'cod_cuenta_iva'} = $v_combo_importe->gethtml();
			
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','importe_iva_perc');
		$campoaux->setproperty('value', $arregloPIVA->[0]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$$camposform->{'importe_iva_perc'}	= $campoaux->gethtml();
	}
	else 
	{
		$$camposform->{'tit_perc_iva'} 		= '';
		$$camposform->{'tit_imp_piva'} 		= '';
		$$camposform->{'cod_cuenta_iva'} 	= '';
		$$camposform->{'importe_iva_perc'}	= '';
			
	}		
	
	(my $arregloPGCIA, my $cantPGCIA ) = $comprobanteweb_aux->getDatosPGCIA();
		
	if ( $cantPGCIA > 1 ) 
	{
		return (" No se puede ingresar el comprobante. Tiene más de una percecpcion de GANANCIAS", "");
	}			
		
	if ( $cantPGCIA )
	{
		$$camposform->{'tit_perc_gcia'} 	= 'Percepción Ganancias:';
		$$camposform->{'tit_imp_perc_gcia'} = 'Importe:';
			
		$Std::Config::debugging_digikol->ShowOnDebug('Codigo de Ganancia elegido  :  -> ' . $arregloPGCIA->[0]{'cod_tango'} . "<br> ");	
			
		#==== Importe del impuesto Perc IVA	
		my $v_combo_importe				 = $facturaaux->getCuentaCompras('cod_cuenta_perc_gcia', 'PERC_GCIA', $arregloPGCIA->[0]{'cod_tango'});
		$$camposform->{'cod_cuenta_perc_gcia'} = $v_combo_importe->gethtml();
			
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','importe_perc_gcia');
		$campoaux->setproperty('value', $arregloPGCIA->[0]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$$camposform->{'importe_perc_gcia'}	= $campoaux->gethtml();
	}
	else 
	{
		$$camposform->{'tit_perc_gcia'} 		= '';
		$$camposform->{'tit_imp_perc_gcia'} 	= '';
		$$camposform->{'cod_cuenta_perc_gcia'} 	= '';
		$$camposform->{'importe_perc_gcia'}		= '';
			
	}		
	
	(my $arregloOtrosImp, my $cantOtrosImp ) = $comprobanteweb_aux->getDatosOtrosImpuestos();
	
	if ( $cantOtrosImp > 0 )
	{
		return ("El comprobante tiene otros impuestos asociados. No puede cargarse por ISA", "");
	}			
	
	#==== Campo t_comp Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_comprobante');
	$tag->setproperty('value', $comprobanteweb_aux->getProperty('id_comprobante'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$hidden_html.= ' ' . $tag->gethtml();
	#==== Campo t_comp Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cod_barras');
	$tag->setproperty('value',  $Cmp::Config::prefijo_img_web . 
									$comprobanteweb_aux->getProperty('id_comprobante'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$hidden_html.= ' ' . $tag->gethtml();
					
	#==== Campo n_comp Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_n_comp');
	$tag->setproperty('value', $comprobanteweb_aux->getProperty('nro_comprobante'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$hidden_html.= ' ' . $tag->gethtml();
					

	return $txt_errores, $hidden_html;
}

sub armoTablaRenglonesOc {

	my $obj_oc		= shift;
	my $linea_oc	= shift;
	
	my $listado_html = "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
	my $operaux =  $obj_oc->getProperty('obj_operacion');												  

	#==== Header de la Columna oc
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Renglon');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Artículo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_articulo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Artículo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Total');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna importe de la factura
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_fact');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Factura');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	(my $arreglorenglones, my $cantrenglones) = $obj_oc->GetDatosLineaOC();
	my $tot_importe_pedido 	= 0;
	my $validaciones		= "";
	
	for (my $x_reng=0; $x_reng<$cantrenglones; $x_reng++)
	{
		$listado_html .= "<tr>\n";
		my $content="";
		my $txt_botonera=""; # Para armar el campo seleccion

		my $importe_pedido = $arreglorenglones->[$x_reng]{'CAN_PEDIDA'} * $arreglorenglones->[$x_reng]{'PRECIO'};
		#==== Acumulo Totalizadores
		$tot_importe_pedido += $importe_pedido;
					
		#==== Detalle de la Columna NRO RENGLON
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglorenglones->[$x_reng]{'N_ORDEN_CO'} . "." . $arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_n_orden_co_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'N_ORDEN_CO'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_n_rengl_oc_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		#==== Detalle de la Columna Nro Articulo
		my $content="";
		my $id_puerto = $obj_oc->GetPuertoLineaOC($arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $obj_articulo = Ope::Articulo->new($obj_oc->{'CONEXION'});
		$obj_articulo->getDatosArticuloFromTango($obj_oc->getProperty('id_sucursal'), 
									$arreglorenglones->[$x_reng]{'COD_ARTICU'});
			
		my $descrip_articu  = $obj_articulo->getProperty('descripcion'); 	
		if ( $operaux->getProperty('id_plancuentas' ))
		{
			my $obj_plancuentas = Ope::PlanCuenta->new($obj_oc->{'CONEXION'}, $operaux->getProperty('id_plancuentas'));
			$descrip_articu = $obj_plancuentas->getNombreItemPlanCuentas($obj_articulo->getProperty('id_item'), 
			$obj_articulo->getProperty('id_sucursal'));
		
		}
	
		$content= $descrip_articu . " (" . $id_puerto . ") ";									   
		my $existe_fact = $obj_oc->GetDatosLineaOC_confact($arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		$Std::Config::debugging_digikol->ShowOnDebug("Existe? : " . $existe_fact . "<br>");
		if ( $existe_fact eq 'Y')
		{	
			my $tagimghelp	= Std::HTMLObject->new();	
			$tagimghelp->setproperty('tipo','img');
			$tagimghelp->setproperty('name','img_help_fact' . $x_reng);
			$tagimghelp->setproperty('alt','Ver más información de las Facturas');
			my $atributos=undef;
			$atributos->{'height'}='16';
			$atributos->{'border'}='0';
			$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
			$tagimghelp->setproperty('atributos',$atributos);
	
			my $linktag = Std::HTMLObject->new();	
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkinfooc' . $x_reng);
			$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes . 
											"?action=viewlinea&tipo=popup&tipocomp=OC&nro=" . $arreglorenglones->[$x_reng]{'N_ORDEN_CO'} . 
											"&linea=" . $arreglorenglones->[$x_reng]{'N_RENGL_OC'} . 
											"&id_sucursal=" .  $obj_oc->getProperty('id_sucursal') . "');");
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$content .= " " . $linktag->gethtml();
		}

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cod_articu_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_cod_articu_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'COD_ARTICU'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

	
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($importe_pedido);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle Cargar importe factura al renglon
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','importe_fact_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		$listado_html .= "</tr>\n";

	}
	$listado_html .= "</tr>\n";
	#==== Campo tipocomp Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cantrenglones');
	$tag->setproperty('value', $cantrenglones);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml();
		
	$listado_html .= "</tr>\n" ; 
	$listado_html .= "<tr>\n";

	## Agrego linea final
	
	#====  Pie de la Columna Renglon
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();

	#====  Pie de la Columna Descuento Invisible
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_articulo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
	
	#==== Boton Check
   	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','button');
	$tag->setproperty('name','boton_sum_tot');
	$tag->setproperty('value','Calcular Total');
	my $atributos=undef;
	$atributos->{'onclick'} ='sum_importes(this);';
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "<td colspan=\"3\"><div align=\"right\">\n" ; 
	$listado_html.= $tag->gethtml();
	$listado_html .= "</div></td>\n" ;
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','text');
	$tag->setproperty('name','importe_factura_ingresado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('value', '');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "<td>\n" ; 
	$listado_html.=$tag->gethtml();
	$listado_html .= "</td>\n" ; 

	
	$listado_html .= "</table>\n" ;
	return $listado_html;
}

sub armoComboCodcomp{
	my $cod_comp	     		= shift;
	my $tipo_selected		= shift;
	my $tipo_comprobante	= shift;
	my $id_sucursal_input	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '1';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($cod_comp,$tipo_selected);
	
	
	$combotipomoneda->addopcion('1'   ,'COMUN');
	$combotipomoneda->addopcion('2'  ,'CREDITO');
	
	return $combotipomoneda;
}

sub armoComboTipoMoneda{
	my $mon_cte	     		= shift;
	my $tipo_selected		= shift;
	my $id_sucursal_input	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	
	if ( $id_sucursal_input == 1 or $id_sucursal_input == 7  or $id_sucursal_input == 10  )
	{	
		$combotipomoneda->addopcion('0'   ,'DOLARES');
		$combotipomoneda->addopcion('1'  ,'PESOS');
	} else { 
		$combotipomoneda->addopcion('0'   ,'DOLARES');
	}
	
	return $combotipomoneda;
}

sub armoComboTipoCredito {
	
	my $sucursal = shift;
	my $nc_credito = shift;
	##===== Inicializo Combos
	my $txt_combosucursal 	="<SELECT id=\"tipo_comp\" name=\"tipo_comp\" onChange=\"disableCampos()\">\n";
	$txt_combosucursal		.="<option value=\"NC\" selected> Nota de Crédito </option>\n";
	if ($nc_credito eq '1'){
		if ($sucursal ne 7 and $sucursal ne 10)
		{
			$txt_combosucursal		.="<option value=\"NCI\"> Nota de Crédito Interna </option>\n";
		}	
	}
	$txt_combosucursal		.="</SELECT>\n";
		
	##===== Inicializo Script	
	my $txt_java.="\n<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.=" function disableCampos(){\n";
    $txt_java.=" if (document.getElementById(\"tipo_comp\").value == \"NCI\") {\n";
	$txt_java.=" 	document.getElementById(\"n_comp\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"n_comp\").value='--AUTO--';\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib2\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib3\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_iva\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib2\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib3\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"importe_iva_perc\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"cod_barras\").disabled=true;\n";
	$txt_java.=" 	document.getElementById(\"cod_barras\").value='--';\n";
	$txt_java.=" }else {\n";
    $txt_java.="    document.getElementById(\"n_comp\").disabled=false;\n";
	$txt_java.="    document.getElementById(\"n_comp\").value='';\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib2\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_ib3\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"cod_cuenta_iva\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib2\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"importe_ib3\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"importe_iva_perc\").disabled=false;\n";
	$txt_java.=" 	document.getElementById(\"cod_barras\").disabled=false;\n";
    $txt_java.="  }\n";
	$txt_java.=" }\n";
	$txt_java.="//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_combosucursal,  $txt_java);
}

sub armoComboTipoDebito {
	
	my $sucursal = shift;
	##===== Inicializo Combos
	my $txt_combosucursal 	="<SELECT id=\"tipo_comp\" name=\"tipo_comp\" onChange=\"disableCampos()\">\n";
	$txt_combosucursal		.="<option value=\"FAC\" selected>Factura</option>\n";
	$txt_combosucursal		.="<option value=\"ND\">Nota de Débito</option>\n";
			
	
	$txt_combosucursal		.="</SELECT>\n";
		
	

	return ($txt_combosucursal);
}


