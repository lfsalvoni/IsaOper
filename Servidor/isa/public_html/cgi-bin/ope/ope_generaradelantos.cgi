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
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Cliente;
use Ope::Documento;
use Pag::Config;
use Tango::Adelanto;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');
use Cmp::Config;
use Cmp::Comprobantes;

# Porción de código para levantar el archivo seleccionado
#-----------------------------------------------------------------------------------------------------------------------------
$CGI::POST_MAX = 1024 * 10000;  
my $upload_dir = "../../";  
my $query = new CGI;  
my $filename ="";
my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
$mon += 1;
my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
#----------------------------------------------------------------------------------------------------------------------------- 


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="generoAdelantos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("t_comp");
my $nro_input			= $param->getparam("nro_comp");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");
my $orden_operacion		= $param->getparam("orden_operacion");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $cod_provee_input	= $param->getparam("cod_provee");

if (!($action))
	{$action = "filtros";}
	
if (!($orden_operacion))
	{$orden_operacion = "operacion";}	

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
  
if ($query->param('id_sucursal'))
	{$id_sucursal_input = $query->param('id_sucursal');}	
	
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	
	my $comprobante_aux = Cmp::Comprobantes->new($conexionbd->conexion()); 

	if ($action eq "filtros")
		{
			# Action que presenta la pantalla de filtros.
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcreoAdelantos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $sucur_usu	 = $usuario->getSucursalUsuario();
			
			$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL :  -> ' . $id_sucursal_input . "<br> ");
					
			if (!$id_sucursal_input )
			{
				$id_sucursal_input = 1;
			}			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 		
			# Nro de operación
			#my $v_combo_operaciones		= &ArmoComboOperaciones($orden_operacion, $sucursal_aux->getProperty('dblink'));
			#$camposform->{'id_operacion'}  =  $v_combo_operaciones->gethtml('Y', '', 'value', 'asc');
			
            #==== Sucursal y Proveedor
			
			#($camposform->{'id_sucursal'},$camposform->{'proveedor'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesProveedores(
			#																			 $query->param('id_sucursal')
			#																			,$query->param('proveedor'),
			#																			'id_sucursal', 'proveedor', 
			#																			'pag_liscancel', 
			#																			$usuario->getProperty('id_usuario'));
			#==== Campo sucursal operaciones prove
				(  $camposform->{'id_sucursal'}
				 , $camposform->{'id_operacion'}
				 , $camposform->{'proveedor'}
				 , $camposform->{'script_combos'} 
				) = $sucursal_aux->armoComboSucursalesOperacionesProve(
											$sucur_usu,
											'',
											'',
											'id_sucursal', 
											'id_operacion', 
											'proveedor', 
											'pag_liscancel',
											 $usuario->getProperty('id_usuario'));
            
   
			#==== Campo de Cotización
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','cotizacion');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
    		$campoaux->setproperty('atributos',$atributos);
    		$camposform->{'cotizacion'} 	= $campoaux->gethtml();
			
			# Tipo de moneda
			my $v_combo_tipo_mon		= &armoComboTipoMoneda('moneda',$query->param('moneda'));	
			$camposform->{'moneda'} 	= $v_combo_tipo_mon->gethtml();
			
						
			#==== Campo de Importe
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','importe');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
    		$campoaux->setproperty('atributos',$atributos);
    		$camposform->{'importe'} 	= $campoaux->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_imagen');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_imagen'}	= $campoaux->gethtml();
			
			
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar Adelanto');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			
			$camposform->{'action_form'}	= $Ope::Config::cgiaddadelantos . "?action=guardar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
		}
	elsif ($action eq "guardar")
		{			
		    
		    my $result  		= "";
			my $txt_errores		= "";
			
			my $id_imagen; 
			
			my $proaux		= Tango::Adelanto->new($conexionbd->conexion());
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input);
			
			my $upload_filehandle = $query->upload("archivo_comprobante");
			my ($ext) = $upload_filehandle =~ /(\.[^.]+)$/;

			if ( !$upload_filehandle ){
				$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>No se subió archivo. Por favor cargar. " ;
			}elsif($ext ne '.pdf'){
				$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>La extensión del archivo debe ser pdf. " ;
			}
			
			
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
						my $new_path = Ope::Documento->getImgRoute($id_imagen);
						
						my $archivo = $Ope::Config::dirimagenes_ar . "/" . $new_path .$id_imagen . "." . $Ope::Config::ext_img ;
						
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
							$proaux->setProperty('id_imagen', $id_imagen);
						
						
							if ($txt_errores)
							{
								$txt_errores = " El comprobante no pudo cargarse . Comunicarse con el administrador  !!!. ";
							} 
								
						} ### else if hay imagen.
				} # else se pudo tomar nro.	
				
				##($txt_errores, $importe) = &validoImporteOP();	
				$txt_errores .= &validoDatosPRO($id_imagen);	
			}
			
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
			
				my $operacionaux 	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->getIdfromNroExterno( $query->param('id_operacion') );
				$Std::Config::debugging_digikol->ShowOnDebug('ID OPERACION :  -> ' . $operacionaux->getProperty('id_operacion') . "<br> ");
				my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion(), $id_sucursal_input,
										$query->param('proveedor'));
				$Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR :  -> ' . $query->param('proveedor') . "<br> ");
				$proaux->setProperty('COD_PROVEE', 		$proveedoraux->getProperty('cod_ext_proveedor'));
				$proveedoraux->getDatosFromCod($id_sucursal_input, $proaux->getProperty('COD_PROVEE'));
				my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
				$proaux->setProperty('id_sucursal', 		$id_sucursal_input);
				$proaux->setProperty('id_operacion', 		$operacionaux->getProperty('id_operacion'));
				$proaux->setProperty('id_usuario', 			$usuario->getProperty('id_usuario'));
				$proaux->setProperty('sucursal_dblink', 	$sucursal_aux->getProperty('dblink'));
				$proaux->setProperty('CAT_IVA', 			$rec_provee_tango->{'cond_iva'});
				if ( length($operacionaux->getProperty('nro_ext_operacion')) eq 5 )
				{
					$proaux->setProperty('COD_SECTOR', 		 	$operacionaux->getProperty('nro_ext_operacion'));
				}
				if ( $operacionaux->getProperty('cofco') eq 'Y')
				{
					$proaux->setProperty('COD_GASTO', '001');
				
				}
				$proaux->setProperty('COD_CLASIF', 		 $query->param('id_operacion')	);
				$proaux->setProperty('D_CITI_OPERA', 		$rec_provee_tango->{'citi_opera'});
				$proaux->setProperty('CUIT', 			$rec_provee_tango->{'n_cuit'});
				$proaux->setProperty('NOMBRE_PROVEE', 	$rec_provee_tango->{'nom_provee'});
				$proaux->setProperty('COTIZACION', 		$query->param('cotizacion'));
				$proaux->setProperty('T_COMP', 		'PRO');
				my $importe_en_dolares = sprintf("%.2f", $query->param('importe'));
				$proaux->setProperty('UNIDADES', 	$importe_en_dolares	);
				$proaux->setProperty('IMPORTE_EX', 	$importe_en_dolares );
				$proaux->setProperty('SUBT_EXENT', 	$importe_en_dolares );
				$proaux->setProperty('LEYENDA', 	$id_imagen );
				my $importe_en_pesos = sprintf("%.2f", $query->param('importe') * 
											$query->param('cotizacion'));
				$proaux->setProperty('IMPORTE_TO', $importe_en_pesos );	
				$proaux->setProperty('MON_CTE',    $query->param('moneda'));	
				$proaux->setProperty('ID_MODELO_ASIENTO_CP',    1);	
				$Std::Config::debugging_digikol->ShowOnDebug('COD_CLASIF:  -> ' . $query->param('id_operacion') . "<br> ");
				
				my $n_pro = "";
				if ( ! $txt_errores ){
						(my $v_ncomp_in_c, $n_pro , $result )= $proaux->insert(); 
				}
				if ( $result || $txt_errores ) { 
						$txt_errores ="<br>La PRO no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de listado de comprobantes <a href=\"" 
									. $Ope::Config::cgiliscomprobantes . "\">Click Aquí</a>";	
				}else{	
					
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">PRO " . $n_pro . " Creada ! <br><br>" ;
					$pantalla .= "<br><br>Para ir a la pantalla de la operacion <a href=\"" 
									. $Ope::Config::cgicotizar . "?action=view&id=" . 
										$operacionaux->getProperty('id_operacion') . "\">Click Aquí</a>";
				}					
			}					
	} elsif ($action eq "reversar")
		{			
		    
		    my $result  		= "";
			my $txt_errores		= "";
			#my $importe			= 0.00;
			
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input);
			my $proaux		= Tango::Adelanto->new($conexionbd->conexion(), 
													$id_sucursal_input, 
													$tipocomp_input, 
													$nro_input,
													$cod_provee_input);
								
			##($txt_errores, $importe) = &validoImporteOP();	
			$txt_errores = &validoDatosPRC( $proaux);	
			my $prcaux = Tango::Adelanto->new($conexionbd->conexion());
			$prcaux->setProperty('sucursal_dblink', 	$sucursal_aux->getProperty('dblink'));
			$prcaux->setProperty('N_COMP', 		$nro_input);
			$prcaux->setProperty('COD_PROVEE', 	$cod_provee_input);

			my $existe_prc = $prcaux->existePrc();
			if ($existe_prc){
				
				$txt_errores .= "Ya hay una PRC creada para este comprobante.";
			}
																					$Std::Config::debugging_digikol->ShowOnDebug('Unidades en reversar : ' . $proaux->getProperty('UNIDADES') . " --- "  . '<br>');
			
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
					$pantalla .= "<input type=\"button\" onclick=\"location.replace(document.referrer);\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
			
				my $operacionaux 	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->getIdfromNroExterno( $proaux->getProperty('COD_CLASIF') );
				my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
				$proveedoraux->getDatosFromCod($id_sucursal_input, $proaux->getProperty('COD_PROVEE'));
				my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
				$prcaux->setProperty('id_sucursal', 		$id_sucursal_input);
				$prcaux->setProperty('sucursal_dblink', 	$sucursal_aux->getProperty('dblink'));
				$prcaux->setProperty('id_operacion', 		$operacionaux->getProperty('id_operacion'));
				$prcaux->setProperty('id_usuario', 			$usuario->getProperty('id_usuario'));
				$prcaux->setProperty('COD_PROVEE', 			 $proaux->getProperty('COD_PROVEE'));
				$prcaux->setProperty('CAT_IVA', 			$rec_provee_tango->{'cond_iva'});
				$prcaux->setProperty('COD_SECTOR', 		 	'');
				#$prcaux->setProperty('D_CITI_OPERA', 		$rec_provee_tango->{'citi_opera'});
				#$prcaux->setProperty('D_CITI_TIPO', 		'N');
				$prcaux->setProperty('CUIT', 				$rec_provee_tango->{'n_cuit'});
				$prcaux->setProperty('NOMBRE_PROVEE', 		$rec_provee_tango->{'nom_provee'});
				$prcaux->setProperty('COTIZACION', 			$proaux->getProperty('COTIZACION'));
				$prcaux->setProperty('T_COMP', 				'PRC');
				$prcaux->setProperty('N_COMP', 				$proaux->getProperty('N_COMP'));
				$prcaux->setProperty('UNIDADES', 			$proaux->getProperty('UNIDADES'));
				$prcaux->setProperty('IMPORTE_EX', 			$proaux->getProperty('IMPORTE_EX') );
				$prcaux->setProperty('SUBT_EXENT', 			$proaux->getProperty('SUBT_EXENT'));
				$prcaux->setProperty('IMPORTE_TO', 			$proaux->getProperty('IMPORTE_TO') );	
				$prcaux->setProperty('MON_CTE',    			$proaux->getProperty('MON_CTE'));	
				$prcaux->setProperty('COD_CLASIF',    		$proaux->getProperty('COD_CLASIF'));	
				$prcaux->setProperty('COD_GASTO',    		$proaux->getProperty('COD_GASTO'));
				$prcaux->setProperty('ID_MODELO_ASIENTO_CP', 5 );
				
				
				my $n_pro = "";
				if ( ! $txt_errores ){
						(my $v_ncomp_in_c, $n_pro , $result )= $prcaux->insert(); 
				}
				if ( $result || $txt_errores ) { 
						$txt_errores ="<br>La PRC no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de listado de comprobantes <a href=\"" 
									. $Ope::Config::cgiliscomprobantes . "\">Click Aquí</a>";	
				}else{	
					
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">PRC " . $n_pro . " Creada ! <br><br>" ;
					$pantalla .= "<br><br>Para ir a la pantalla de la operacion <a href=\"" 
									. $Ope::Config::cgicotizar . "?action=view&id=" . 
										$operacionaux->getProperty('id_operacion') . "\">Click Aquí</a>";
				}					
			}					
	}
	else
		{my $pantalla = "Acción Inválida";}
		

	          #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Generar Adelantos');
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
	
    return 1;
}

sub armoComboTipoMoneda{
	my $mon_cte	     		= shift;
	my $tipo_selected		= shift;
	
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	
	$combotipomoneda->addopcion('0'   ,'DOLARES');
	
	
	return $combotipomoneda;
}

sub ArmoComboOperaciones {

	my $orden_operacion 	= shift;
	my $schema				= shift;
	
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst ="";
	$queryst.=" SELECT ";
	$queryst.="     " . $Tango::Config::campo_id_operacion . " id_operacion,  " . $Tango::Config::campo_desc_operacion . " nombre_operacion ";
	$queryst.=" FROM " . $schema . $Tango::Config::tablaoperaciones ;
	if ( $orden_operacion eq "operacion")
	{ 
		$queryst.=" ORDER BY id_operacion DESC ";
	}else{
		$queryst.=" ORDER BY nombre_operacion ASC ";
	}

	$Std::Config::debugging_digikol->ShowOnDebug('Sentencia aplicarventas combo operaciones :  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_operacion', '', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		if ( $orden_operacion eq "operacion")
		{
				$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'}, $arreglooperacion->[$x_operacion]{'id_operacion'} . " - " .
																				 $arreglooperacion->[$x_operacion]{'nombre_operacion'} );
		}else{
				$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},  $arreglooperacion->[$x_operacion]{'nombre_operacion'} . " - " .
																				$arreglooperacion->[$x_operacion]{'id_operacion'} );
		}																		
	 }

	return $combotipo;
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


# NO SE UTILIZA MAS 
# Se muestra la moneda de los Cbtes Seleccionados
sub ArmoComboMonedas{
	my $mon_cte	     	= shift;
	my $tipo_selected	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	$combotipomoneda->addopcion('0'   ,'DOLARES');
	$combotipomoneda->addopcion('1'  ,'PESOS');
	
	return $combotipomoneda;
}

# ================================================================
# Function validoDatosPRO
# Llamada x : 
# Devuelve: errores si los hubiera, e importe correspondiente a la suma de los cheques - importe op en la moneda que se pague.
# ================================================================
sub validoDatosPRO () { 
	my $id_imagen 		= shift;
	my $txt_errores     = "";
	
	my $operacionaux 	= Ope::Operacion->new($conexionbd->conexion());
	
	# ================================================================
	# Valido el importe
	# ================================================================
	
	if ( !$query->param('id_operacion') ) { # USD
		$txt_errores .="<br> Debe seleccionarse una operación <br>";
	}
	
	if ( $query->param('id_operacion') ) {
	
		$operacionaux->getIdfromNroExterno( $query->param('id_operacion') );
		$Std::Config::debugging_digikol->ShowOnDebug('ID OPERACION :  -> ' . 
									$operacionaux->getProperty('id_operacion') . "<br> ");
		if ( !$operacionaux->getProperty('id_operacion'))
		{
			$txt_errores .="<br> No hay operación cargada en ISA <br>";
		}	
	}
	
	if ( $query->param('id_sucursal') ne "1" && $query->param('id_sucursal') ne "7" ) { 
		$txt_errores .="<br> Los adelantos solo se crean para ISA_AR y Navijet. <br>";
	}
    
	if ( !$query->param('proveedor') or $query->param('proveedor') eq '0' ) { 
		$txt_errores .="<br> Debe cargarse proveedor <br>";
	}
	
	if ( !$query->param('importe') or $query->param('importe') <= 0.00 ) { # USD
		$txt_errores .="<br> Debe cargarse un importe  o no puede ser menor o igual a cero <br>";
	}
				
	if ( !$query->param('cotizacion') or $query->param('cotizacion') <= 0.00)
	{
			$txt_errores .="<br> La cotización no fue ingresada o no puede ser menor o igual a cero <br>";
	}
	
	if ( !$id_imagen )
	{
			$txt_errores .="<br> Se debe obtener un código de imagen. <br>";
	}
	
	### Acá puede que la imagen no esté....en ese caso ver de setear el campo sucursal.
	$Std::Config::debugging_digikol->ShowOnDebug('Codigo de barras ---> ' . $id_imagen . ' <br>');
	my $documentoaux 	= Ope::Documento->new($conexionbd->conexion(), 
									$id_sucursal_input,
									$id_imagen);
	$documentoaux->setProperty('id_sucursal', $id_sucursal_input);							
	$documentoaux->setProperty('id_imagen', $id_imagen);							
				
	### Validación si existe Imagen con este nombre.
	if ( $documentoaux->existeImagen() and $id_imagen)
	{		
			$txt_errores .="<br> La imagen ya fue cargada para otro comprobante. <br>";
	} 

	if ( !$documentoaux->existeArchivoImagen($id_imagen))
	{		
		$txt_errores .="<br> La imagen no fue escaneada. <br>";
	} 

	##return ( $txt_errores, $importe_op_fmt);
	return  $txt_errores;

}

# ================================================================
# Function validoDatosPRC
# Llamada x : 
# Devuelve: errores si los hubiera, e importe correspondiente a la suma de los cheques - importe op en la moneda que se pague.
# ================================================================
sub validoDatosPRC () { 

	my $proaux	= shift;
		
	my $txt_errores     = "";
	
	if ( !$proaux->getProperty('T_COMP') or !$proaux->getProperty('N_COMP') )
	{
		$txt_errores .= "<br> No está definido el comprobante....<br>";
	}	
	##return ( $txt_errores, $importe_op_fmt);
	return  $txt_errores;

}



sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $forminput		= shift;

	 $Std::Config::debugging_digikol->ShowOnDebug('FORMNAME: ' . $query->param('formname') . '<br>');
	my $txt_errores="";
	
	if ($nextaction eq "alta")
	{
	 $nextaction = 'alta';
	 return $action, $txt_errores;
	}elsif ($nextaction eq "listar")
		{
			if ( $query->param('tipocomp') eq 'PL' && $query->param('impresion') eq 'F' && $query->param('tipo_filtro') ne 'F'){
				$nextaction = 'filtrarops';
				return $nextaction, $txt_errores;
			}	
		}

   return $nextaction, $txt_errores;
}
## Fin ValidoInput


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
