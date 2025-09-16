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
use Tango::OP;
use Tango::Cbte_CPA;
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
use Pag::Config;
use Tango::Preliquidacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 
my $varonload = "";

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

		$Std::Config::debugging_digikol->ShowOnDebug(" usuario --> " .$usuario->getProperty('id_usuario') . "   <br>");

my $id_programa="aprobaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);



my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $cod_provee_input	= $param->getparam("cod_provee");

my $sucursal_aux		= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input);

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

if( $action eq 'listar' )
{
	if ($forminput->getfield('estado_comp') eq 2 or $forminput->getfield('estado_comp') eq 1)
	{
		$action ="listar_aprobrec";
	} 
}

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 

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

	if ($action eq "filtros")
	{
		# Action que presenta la pantalla de filtros.
		my $tempform = Std::Template->new();
			
		$tempform->setruta($Ope::Config::formfiltrosaprobaciones);
		$tempform->setheaderhtml(0);
		
		my $camposform;
		my $validaciones="";
		my $operacionaux = Ope::Operacion->new(	$conexionbd->conexion());
		my $grupo_usu	 = $usuario->getGrupoUsuario();		
		my $sucur_usu	 = $usuario->getSucursalUsuario();
		
		
		#==== Campo sucursal operaciones prove
		(  $camposform->{'id_sucursal'}
		 , $camposform->{'cod_clasif'}
		 , $camposform->{'proveedor'}
		 , $camposform->{'script_combos'} 
		) = $sucursal_aux->armoComboSucursalesOperacionesProveAprob(
									$sucur_usu,
									'',
									'',
									'id_sucursal', 
									'cod_clasif', 
									'proveedor', 
									'liscomprobantesAprob',
									 $usuario->getProperty('id_usuario'));


		my $v_tipo_comp		   		= &armoComboTiposComp();
		$camposform->{'estado_comp'}  =  $v_tipo_comp->gethtml('Y', '', 'value', 'asc');
			
		#==== Tipo de Comprobante
		my $v_combo_comprobantes	= &ArmoComboComprobantes();
		$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');
			
		
        #==== Fecha Desde emision 
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fd_emision');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fd_emision'} = $campoaux->gethtml();

		#==== Fecha Hasta emision
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fh_emision');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fh_emision'} = $campoaux->gethtml();
			
		 #==== Fecha Desde 
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fd_registro');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fd_registro'} = $campoaux->gethtml();

		#==== Fecha Hasta
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fh_registro');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fh_registro'} = $campoaux->gethtml();
		
				
		#==== Checkbox para imprimir	
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','checkbox');
		$campoaux->setproperty('name','cb_operaciones');
		$campoaux->setproperty('value','N');
		my $atributos=undef;
		$atributos->{'maxlength'}='10';
		
		$Std::Config::debugging_digikol->ShowOnDebug(" grupo_usu --> " . $grupo_usu . "   <br>");
		
		if ( $grupo_usu eq 'dis' or $grupo_usu eq 'admdis')
		{
			$campoaux->setproperty('checked',1);
			##$atributos->{'checked'}= 1;
		}else {
			$campoaux->setproperty('checked',0);
		}	
		$campoaux->setproperty('atributos',$atributos);			 
		$camposform->{'cb_operaciones'} = $campoaux->gethtml();

		$camposform->{'txt_errores'}	= $txt_errores;			

		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Listar Comprobantes');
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
		
		my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
		$camposform->{'salida'}    		= $v_combo_salida->gethtml();
		
		
		$camposform->{'action_form'}	= $Ope::Config::cgiaprobaciones . "?action=listar";

		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
			
	}
	elsif ($action eq "listar")
	{
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "2" || $id_sucursal_input eq "7" || $id_sucursal_input eq "8" || $id_sucursal_input eq "10")
			{
				( my $cantcomprobantes, my $resultado ) =&listoComprobantesPendientes($id_sucursal_input);	
				if ( $cantcomprobantes eq 0 )
				{
					$pantalla = $resultado;
				} elsif ( $forminput->getfield('salida') eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

				}else{

						my $tempform = Std::Template->new();
						$tempform->setruta($Ope::Config::formcompaaprob);
						$tempform->setheaderhtml(0);
					
						my $camposform;
						#==== Texto de Errores
						$camposform->{'txt_errores'}	= "";
						my $validaciones = "";

						$camposform->{'LISTADO_GENERICO'} =$resultado;
						
						#==== Boton Check
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','button');
					$campoaux->setproperty('name','boton_check');
					$campoaux->setproperty('value','Check All');
					my $atributos=undef;
					$atributos->{'onclick'} ='checkAll(document.compaaprob.selectcomp); ';
					$campoaux->setproperty('atributos',$atributos);
					$camposform->{'boton_check'} 	= $campoaux->gethtml();
							
					#==== Boton Unckeck
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','button');
					$campoaux->setproperty('name','boton_uncheck');
					$campoaux->setproperty('value','UnCheck All');
					$atributos->{'onclick'} ='uncheckAll(document.compaaprob.selectcomp); ';
					$campoaux->setproperty('atributos',$atributos);
					$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

						
						
						#==== Boton Submit
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','submit');
						$campoaux->setproperty('name','boton');
						$campoaux->setproperty('value','Aprobar');

						## Defino un hidden con el id_sucursal 
						#==== Campo hidden operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','hid_id_sucursal');
						$tag->setproperty('value', $forminput->getfield('id_sucursal'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
						$camposform->{'boton'} 	= $campoaux->gethtml() . $tag->gethtml() . '	' .  $b_volver;
					
					
						
						# $camposform->{'action_form'}	= "javascript:confirmaurl('¿Confirma la aprobación de todos los comprobantes seleccionados?', '" . 
															# $Pag::Config::cgiliscompaprobacion . "?action=aprobar&"
															# . "id_sucursal=" . $id_sucursal_input . "');";
						
						$camposform->{'action_form'}	= $Ope::Config::cgiaprobaciones . "?action=confirmar&"
															. "id_sucursal=" . $id_sucursal_input ;
												
									
						$tempform->setcampos($camposform);
						$pantalla = $tempform->parsear();
						
					}
			} else{
				   $pantalla= "No se pueden realizar aprobaciones para la empresa seleccionada! ";
				} 
			
	}	
	elsif ($action eq "listar_aprobrec")
	{
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "2" || $id_sucursal_input eq "7" || $id_sucursal_input eq "8" || $id_sucursal_input eq "10")
			{
				( my $cantcomprobantes, my $resultado ) =&listoComprobantesPendientes($id_sucursal_input);	
				if ( $cantcomprobantes eq 0 )
				{
					$pantalla = $resultado;
				} elsif ( $forminput->getfield('salida') eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

				}else{

						my $tempform = Std::Template->new();
						$tempform->setruta($Ope::Config::formcompaaprob);
						$tempform->setheaderhtml(0);
					
						my $camposform;
						#==== Texto de Errores
						$camposform->{'txt_errores'}	= "";
						my $validaciones = "";

						$camposform->{'LISTADO_GENERICO'} =$resultado;
						
						my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
						$camposform->{'boton'} 	=   $b_volver;
					
							if ($forminput->getfield('estado_comp') eq 1)
						{
							
													#==== Boton Check
							my $campoaux = Std::HTMLObject->new();	
							$campoaux->setproperty('tipo','button');
							$campoaux->setproperty('name','boton_check');
							$campoaux->setproperty('value','Check All');
							my $atributos=undef;
							$atributos->{'onclick'} ='checkAll(document.compaaprob.selectcomp); ';
							$campoaux->setproperty('atributos',$atributos);
							$camposform->{'boton_check'} 	= $campoaux->gethtml();
									
							#==== Boton Unckeck
							my $campoaux = Std::HTMLObject->new();	
							$campoaux->setproperty('tipo','button');
							$campoaux->setproperty('name','boton_uncheck');
							$campoaux->setproperty('value','UnCheck All');
							$atributos->{'onclick'} ='uncheckAll(document.compaaprob.selectcomp); ';
							$campoaux->setproperty('atributos',$atributos);
							$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

						
						
							#==== Boton Submit
							my $campoaux = Std::HTMLObject->new();	
							$campoaux->setproperty('tipo','submit');
							$campoaux->setproperty('name','boton');
							$campoaux->setproperty('value','Desreclamar');
	
							## Defino un hidden con el id_sucursal 
							#==== Campo hidden operacion
							my $tag = Std::HTMLObject->new();	
							$tag->setproperty('tipo','hidden');
							$tag->setproperty('name','hid_id_sucursal');
							$tag->setproperty('value', $forminput->getfield('id_sucursal'));
							my $atributos=undef;
							$tag->setproperty('atributos',$atributos);
							my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
							$camposform->{'boton'} 	= $campoaux->gethtml() . $tag->gethtml() . '	' .  $b_volver;
							
							$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . "?action=desreclamar_masivo&"
															. "id_sucursal=" . $id_sucursal_input ;
							
						}else{
							$camposform->{'boton_check'} 	= '';
							$camposform->{'boton_uncheck'}	= '';
							$camposform->{'boton'}			= '';
						}
											   
				
						$tempform->setcampos($camposform);
						$pantalla = $tempform->parsear();
						
					}
			} else{
				   $pantalla= "No se pueden realizar pagos para la empresa seleccionada! ";
				} 
			
	} 
	elsif ($action eq "confirmar")
	{
	
		my $tempform = Std::Template->new();
		$tempform->setruta($Ope::Config::formcompaaprob2);
		$tempform->setheaderhtml(0);
				
		my $camposform;
		my $validaciones="";
					
		#==== Texto de Errores
		$camposform->{'txt_errores'}	= $txt_errores;
					
		## Debo validar que todos los comprobantes elegidos sean del mismo proveedor.
		#==== Tabla de Comprobantes
		my $total_op_dol   = 0.0; 
		$camposform->{'comprobantes_elegidos'} = &procesoSeleccion($forminput);
					
		#==== Boton Submit
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Continuar');
		my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
		$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
					
		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
		$camposform->{'action_form'}	= $Ope::Config::cgiaprobaciones . "?action=aprobar&"
															. "id_sucursal=" . $id_sucursal_input ;
						
								
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
					
		
	
	} 
	elsif ($action eq "aprobar")
	{
	
	
		my $txt_errores     = "";
		my $importe_pros_uni	= 0.0;
		my $importe_prcs_uni	= 0.0;
		my $importe_pros_pes	= 0.0;
		my $importe_prcs_pes	= 0.0;
		my $total_a_pagar       = 0.0;
		my $numero; 
		my $compaux;
	
		$Std::Config::debugging_digikol->ShowOnDebug('Valor Cant Comprobantes: ' .  $forminput->getfield('hid_cant_comp') .  " <br>");
			
				
		## Valido de la selección realizada.
		for (my $x_registro=1; $x_registro <=  $forminput->getfield('hid_cant_comp'); $x_registro++)
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug(" COMPROBANTE --> " . $forminput->getfield('hid_t_comp2_' . $x_registro));
			
			if ( $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'FAC'	and 
				 $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'N/C' and 
				 $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'NCI'
				 and $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'ND'
				 and $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'N/D'
				 and $forminput->getfield('hid_t_comp2_' . $x_registro) ne 'NDI'
				 ) 
			{
				$txt_errores .= "<br> El o los comprobantes seleccionados no es un comprobante válido";
			} else {
			
				if ( $forminput->getfield('hid_t_comp2_' . $x_registro) eq 'FAC')
				{
					$compaux = Tango::Factura->new($conexionbd->conexion(),$id_sucursal_input , $forminput->getfield('hid_t_comp2_' . $x_registro),
														$forminput->getfield('hid_n_comp2_' . $x_registro), $forminput->getfield('hid_cod_provee2_' . $x_registro));
				} else {
					$Std::Config::debugging_digikol->ShowOnDebug(" CREDITO !!!  <br>");
					$compaux = Tango::NC->new($conexionbd->conexion(), $id_sucursal_input , $forminput->getfield('hid_t_comp2_' . $x_registro),
														$forminput->getfield('hid_n_comp2_' . $x_registro), $forminput->getfield('hid_cod_provee2_' . $x_registro));
				}
				
				$compaux->setProperty('MONEDA_AUT'		, 'C');
				$compaux->setProperty('USUARIO_AUT'		, 'ISA');
				$compaux->setProperty('USUARIO_MODIF'	, $usuario->getProperty('id_usuario'));
				$txt_errores .= $compaux->aprobar();
			
			}
			
		}

		if ( !$forminput->getfield('hid_cant_comp'))
		{
			$txt_errores = "No se seleccionaron comprobantes para Aprobar!!.";
		}
		
		if ($txt_errores) 
		{
			$txt_errores = "<br>" . $txt_errores . "<br>" ;

			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
			$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
		} else 	{
			### Se aprobaron los comprobantes.
			$pantalla .= "<br> Comprobantes Aprobados!!!  <br>.";
			$pantalla .= "<br><br>Para ir a la pantalla de aprobaciones  <a href=\"" 
				. $Ope::Config::cgiaprobaciones . "\">Click Aquí</a>";
		}		
		
	
	}
	elsif ($action eq "desaprobar")
	{
	
		my $txt_errores     = "";
		my $compaux;
	
					
		if ( $tipocomp_input eq 'FAC')
		{
			$compaux = Tango::Factura->new($conexionbd->conexion(),	$id_sucursal_input , 
																	$tipocomp_input,
																	$nro_input, 
																	$cod_provee_input);
		} else {
			$Std::Config::debugging_digikol->ShowOnDebug(" CREDITO !!!  <br>");
			$compaux = Tango::NC->new($conexionbd->conexion(), $id_sucursal_input , 
																	$tipocomp_input,
																	$nro_input, 
																	$cod_provee_input);
		}
		$compaux->setProperty('USUARIO_MODIF'	, $usuario->getProperty('id_usuario'));		
		$txt_errores .= $compaux->desaprobar();
			
		if ($txt_errores) 
		{
			$txt_errores = "<br>" . $txt_errores . "<br>" ;

			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
			$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
		} else 	{
			### Se desaprobo el comprobante.
			$pantalla .= "<br> Comprobante Desaprobado!!!  <br>.";
			$pantalla .= "<br><br>Para ir a la pantalla de aprobaciones  <a href=\"" 
				. $Ope::Config::cgiaprobaciones . "\">Click Aquí</a>";
		}		
		
	
	}
	else
		{my $pantalla = "Acción Inválida";}
		
    #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Aprobaciones');
	$mensaje->setcuerpo($pantalla);
	$mensaje->setonload($varonload);
    $mensaje->mostrar();
	
    return 1;
}

sub procesoSeleccion {
	my $forminput = shift;
		
		
	my $x_registro = -1;
    	
	my $comps_paraop    = "";
	my $txt_errores     = "";
	my $total_pesos		= 0.0;
	my $total_dolares	= 0.0;
	my $cant_comp 		= 0;
	my $numero; 
	my $compaux;
	
	my $listado_html	="";

    $listado_html .= "\n"; 
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
    $listado_html .= "   <tr>\n";
	
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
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
	
	#==== Header de la Columna Moneda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna  Unidades
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe en USD');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe Total Pesos
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    $listado_html .= "   </tr>\n";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP: ' .  $forminput->getfield('selectcomp') .  " <br>");
	$comps_paraop =  $forminput->getfield('selectcomp');
	$Std::Config::debugging_digikol->ShowOnDebug('Valor comp_paraops: ' . $comps_paraop .  " <br>");
			## Valida que se haya seleccionado al menos un comprobante.
	if ( $comps_paraop eq '')
	{
		$txt_errores = "No se ha seleccionado ningún comprobante.";
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP 2 : ' .  $comps_paraop .  " <br>");		
		## Valido de la selección realizada.
	foreach $x_registro (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
		
		$listado_html .= "   <tr>\n";
        		
	   $cant_comp ++;	
	   #==== Detalle de la Columna Tipo
	    my $vtipo_cbte = $forminput->getfield('hid_t_comp_' . $x_registro);
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $vtipo_cbte);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_n_comp_' . $x_registro));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		#==== Detalle de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_provee_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_nombre_provee_' . $x_registro));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		my $moneda = "PESOS";
		if ( $forminput->getfield('hid_moneda_' . $x_registro) eq '0' )
		{
			$moneda = "DOLARES";
		}
		
		#==== Detalle de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$moneda);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
			

		my $numero  = Std::Numero->new($forminput->getfield('hid_unidades_' . $x_registro));
		my $content = $numero->FormatoNumero('MONEDA');
		#==== Detalle de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		$numero  = Std::Numero->new($forminput->getfield('hid_total_' . $x_registro));
		$content = $numero->FormatoNumero('MONEDA');
		#==== Detalle de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		#
		# SIGNO CBTE
		# 
		my $signo = 1;
		if ( $vtipo_cbte eq 'N/C' or$vtipo_cbte eq 'NCI' ) 
			{$signo = -1;}
		
        $total_pesos 	= $total_pesos 		+ ( $forminput->getfield('hid_total_' . $x_registro) * $signo);
		$total_dolares 	= $total_dolares 	+ ( $forminput->getfield('hid_unidades_' . $x_registro) * $signo);

		#==== Campo hidden tipo de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_t_comp2_' . $cant_comp);
    	$tag->setproperty('value', $vtipo_cbte);
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		#==== Campo hidden nro de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_n_comp2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_n_comp_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_unidades2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_unidades_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_moneda2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_moneda_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		
				
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_provee2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_provee_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_sector2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_sector_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		
		$listado_html .= "   </tr>\n";		
	}	 
	$listado_html.="   <tr>"; 
	#==== Detalle de la columna retenciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL COMPROBANTES');

	my $atributos = undef;
    $atributos->{'colspan'} = '4';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la columna retenciones
	my $content="";
	my $total          = 0.00;
	$total = $total_dolares;
	my $numero = Std::Numero->new($total);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $numero = Std::Numero->new($total_pesos);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total_pesos_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html.="   </tr>";
	
	$listado_html .= "</table>\n";

	#==== Campo hidden cantidad de comprobantes elegidos.
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_cant_comp' );
    $tag->setproperty('value', $cant_comp);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	return $listado_html ;
		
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

sub armoComboTiposComp{
	
	my $combosalida= Std::ComboOpciones->new('estado_comp','0');
	
	$combosalida->addopcion('0'  ,'A pagar');
	$combosalida->addopcion('1'  ,'Reclamados');
	$combosalida->addopcion('2'  ,'Aprobados');
	$combosalida->addopcion('3'  ,'Todos');
	
	return $combosalida;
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

sub listoComprobantesPendientes {

	my $id_sucursal	= shift;
	
	my $pantalla 	= ""; 
	my $estado_comp = "";
			
	my $datos_reclamo;
	
	my $fechaaux 	= Std::Fecha->new();
	my $v_grupo 	= $usuario->getGrupoUsuario();
													
	
 
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Checkbox operaciones:  x' .  $forminput->getfield('cb_operaciones').  "x <br>");	
																																					  
  
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" comp.T_COMP, ";
	$queryst.=" comp.N_COMP, ";
	$queryst.=" comp.COD_PROVEE, ";
	$queryst.= $fechaaux->getSqlServerSelect('comp.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	### $queryst.=" comp.COD_SECTOR, ";
	$queryst.=" comp.RG_3685_COMPROBANTE_COMPRAS, ",
	$queryst.=" comp.COD_CLASIF, ";
	$queryst.=" comp.ESTADO, ";
	$queryst.=" comp.UNIDADES, ";
	$queryst.=" ROUND(comp.IMPORTE_TO, 2) as total, ";
	$queryst.=" comp.IMPORTE_NE as neto, ";
	$queryst.=" comp.IMPORTE_EX as exento, ";
	$queryst.=" comp.MON_CTE, ";
	$queryst.=" comp.COTIZACION, ";
	$queryst.= $fechaaux->getSqlServerSelect('cp54.FECHA_VTO', 'FECHA_VTO') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('comp.FECHA_INGRESO', 'FECHA_INGRESO') . ", ";
	$queryst.=" ipt.NOM_PROVEE,  ";
	$queryst.=" ilt.usuario as usu_carga ";
	$queryst.="FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa . " comp " ;
	$queryst.= "  		LEFT JOIN "; 
	$queryst.= "  		"  . $sucursal_aux->getProperty('dblink') . 
							 $Tango::Config::tablacuoasfacturacpa . "  cp54 ON ( comp.T_COMP = cp54.T_COMP ";
	$queryst.= "  													AND comp.N_COMP = cp54.N_COMP ";
	$queryst.= "  													AND comp.COD_PROVEE = cp54.COD_PROVEE ) ";
	$queryst.= "  		LEFT JOIN isa_log_comprobantes_tango ilt ON ( comp.T_COMP = ilt.T_COMP COLLATE Modern_Spanish_CS_AS ";
	$queryst.= "  													AND comp.N_COMP = ilt.N_COMP COLLATE Modern_Spanish_CS_AS ";
	$queryst.= "  													AND comp.COD_PROVEE = ilt.COD_PROVEE COLLATE Modern_Spanish_CS_AS ";
	$queryst.= "  													AND ilt.id_sucursal = " . $id_sucursal . " ";
	$queryst.= "  													AND ilt.estado = 'ACTIVO'), ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " ipt ";
	$queryst.="WHERE comp.COD_PROVEE		= ipt.COD_PROVEE ";
	$queryst.=" AND	(comp.ESTADO = 'PEN' OR comp.ESTADO = 'CTA' ) ";
	if ($forminput->getfield('cb_operaciones')) ## Listo solo comprobantes operativos.
	{
		$queryst.=" AND	COD_CLASIF <> 'A99999' ";
	}
	if ($forminput->getfield('estado_comp') eq 1) ## Listo solo reclamos
	{
		 $queryst		.="  AND comp.Estado_Aut = 'R' ";
		 $estado_comp 	= "Reclamados";
	} elsif ($forminput->getfield('estado_comp') eq 2) ## Listo solo aprobados
	{
		 $queryst.="  AND comp.Estado_Aut = 'A' ";
		 $estado_comp 	= "Aprobados";
	}elsif ($forminput->getfield('estado_comp') eq 0) ## Listo solo lo listo para pagar.
	{
		 $queryst.="  AND comp.Estado_Aut = '' ";
		 $estado_comp 	= "Pendientes para pagar";
	} else {
		$estado_comp 	= "Pendientes en Tango";
	}
	
    
	if ($forminput->getfield('cod_clasif') ne "" and  $forminput->getfield('cod_clasif') ne "0")
	 {
		 $queryst.="  AND comp.COD_CLASIF = '" . $forminput->getfield('cod_clasif') . "' ";
	 }
	 
     if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 {
		 $queryst.="  AND ipt.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 }

     if ($forminput->getfield('tipocomp') ne " ")
	 {
		if ( $forminput->getfield('tipocomp') eq 'N/C' )
			{ $queryst.="  AND comp.T_COMP IN ('N/C', 'NCI') ";}
		elsif ( $forminput->getfield('tipocomp') eq 'N/D' )
			{ $queryst.="  AND comp.T_COMP IN ('N/D', 'NDI') ";}
		else 
			{ $queryst.="  AND comp.T_COMP = '" . $forminput->getfield('tipocomp') . "' ";}
	 }else{
		 	$queryst.=" AND  comp.T_COMP IN ('FAC', 'N/C', 'NCI', 'N/D', 'ND', 'NDI') ";
	 }

	if ($forminput->getfield('fd_emision') ne "")
		 {
			  my $fd_emision = Std::Fecha->new($forminput->getfield('fd_emision'));
			  if ($fd_emision->esValida())
				 	 {$queryst.="  AND comp.FECHA_EMIS >= '" . $fd_emision->getFecha('DB') . "' ";}			
		 }

	 if ($forminput->getfield('fh_emision') ne "")
		 {
			  my $fh_emision= Std::Fecha->new($forminput->getfield('fh_emision'));
			  if ($fh_emision->esValida())
				 	 {$queryst.="  AND comp.FECHA_EMIS <= '" . $fh_emision->getFecha('DB') . "' ";}			
		 }
	 if ($forminput->getfield('fd_registro') ne "")
		 {
			  my $fd_registro = Std::Fecha->new($forminput->getfield('fd_registro'));
			  if ($fd_registro->esValida())
				 	 {$queryst.="  AND cast(comp.FECHA_INGRESO As Date) >= '" . $fd_registro->getFecha('DB') . "' ";}			
		 }

	 if ($forminput->getfield('fh_registro') ne "")
		 {
		 
			  my $fh_registro= Std::Fecha->new($forminput->getfield('fh_registro'));
			  if ($fh_registro->esValida())
				 	 {$queryst.="  AND cast(comp.FECHA_INGRESO As Date) <= '" . $fh_registro->getFecha('DB') . "' ";}			
		 }	 

	$queryst.=" ORDER BY comp.COD_CLASIF desc, ipt.NOM_PROVEE ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug('Query de comprobantes Pendientes: ' . $queryst .  " <br>");	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes	= $querycomprobantes->getcantfilas();

	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes:  ' . $cantcomprobantes .  " <br>");	
	my $listado_html	="";
	if ( $forminput->getfield('salida') eq 'PT')
	{

		$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		
		if ( $forminput->getfield('estado_comp') ne 2)
		{
			#==== Header de la Columna Nombre Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_seleccion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Selec.');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}	

		#==== Header de la Columna Nombre Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nombre_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$atributos->{'size'}='600';
		$atributos->{'maxlength'}='600';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_t_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Tipo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Numero
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nro.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna tipo afip
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipo_afip');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','T.AFIP');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emisio');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fec.Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Operación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha Registro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_registro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fec.Registro');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cotización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Moneda');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidades');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Total en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		if ( $v_grupo ne 'dis' and  $v_grupo ne 'admdis' )
		{

			#==== Header de la Columna Importe_to
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe_to');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Total en $');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Importe_ne
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe_ne');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Neto Gravado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Importe_ex
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe_ex');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','No gravado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		} else {
			#==== Header de la Columna Total IVA Perc
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe_piva');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Perc.IVA');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Total IIBB
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe_iibb');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Perc.IIBB');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
	
		}	
		
		#==== Header de la Columna usuario carga
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_usu_carga');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Ingresado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		if ( $forminput->getfield('estado_comp') eq 1 or $forminput->getfield('estado_comp') eq 2)
		{
			#==== Header de la Columna Usuario
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_usuario');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Aprob/Recl');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			if ( $forminput->getfield('estado_comp') eq 1 )
			{
				#==== Header de la Columna Motivo del reclamo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tit_motivo_reclamo');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
				$tag->setproperty('content','Motivo Reclamo');
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Header de la Columna Fecha aprobación
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');			  
				$tag->setproperty('name','tit_fecha_recla');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
				$tag->setproperty('content','Fecha.Reclamo');
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			} else {
				#==== Header de la Columna Fecha aprobación
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tit_fecha_aprob');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
				$tag->setproperty('content','Fecha.Aprob');
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			}
			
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

		
		$listado_html .= "</tr>\n";
	}
	my $arreglo_listado; 
	my $compaux;
	my $ind_ope = 0;
	my $tipo_afip;
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
	 
		$tipo_afip = 'COMUN';	
		### Defino los valores para el campo nuevo 
		if ( 	$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'} eq '201' ||
				$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'} eq '202' ||
				$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'} eq '203' ||
				$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'} eq '211' ||
				$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'} eq '213'
			)
		{
			$tipo_afip = 'CREDITO';
		}		
		
		if ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'FAC' )
		{
			## Es factura
			$compaux = Tango::Factura->new($conexionbd->conexion(), $id_sucursal, 
												$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		} elsif ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'N/C' or  $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'NCI')
		{
			## Es nota de crédito
			$compaux = Tango::NC->new($conexionbd->conexion(), $id_sucursal, 
												$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		}
		elsif ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'N/D' or  $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'NDI')
		{
			## Es nota de crédito
			$compaux = Tango::Cbte_CPA->new($conexionbd->conexion(), $id_sucursal, 
												$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
												$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
		}
	$Std::Config::debugging_digikol->ShowOnDebug("Dentro del for.... <br>");	
		####
		if ( $forminput->getfield('salida') eq 'EX')
		{
						$arreglo_listado->[$ind_ope]{'NOM_PROVEE'}	 	= $arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'};
						$arreglo_listado->[$ind_ope]{'COD_PROVEE'}		= $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'};
						$arreglo_listado->[$ind_ope]{'T_COMP'} 			= $arreglocomprobantes->[$x_comprobantes]{'T_COMP'};
						$arreglo_listado->[$ind_ope]{'N_COMP'} 			= $arreglocomprobantes->[$x_comprobantes]{'N_COMP'};
						$arreglo_listado->[$ind_ope]{'T_AFIP'} 			= $tipo_afip;
						$arreglo_listado->[$ind_ope]{'FECHA_EMIS'}		= $arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'};
						$arreglo_listado->[$ind_ope]{'FECHA_REGISTRO'}	= $arreglocomprobantes->[$x_comprobantes]{'FECHA_INGRESO'};
						$arreglo_listado->[$ind_ope]{'COD_CLASIF'}		= $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'};
						$arreglo_listado->[$ind_ope]{'MON_CTE'}			= $arreglocomprobantes->[$x_comprobantes]{'MON_CTE'};
						$arreglo_listado->[$ind_ope]{'UNIDADES'}		= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
						$arreglo_listado->[$ind_ope]{'total'}			= $arreglocomprobantes->[$x_comprobantes]{'total'};
						$arreglo_listado->[$ind_ope]{'neto'}			= $arreglocomprobantes->[$x_comprobantes]{'neto'};
						$arreglo_listado->[$ind_ope]{'exento'}			= $arreglocomprobantes->[$x_comprobantes]{'exento'};
						$arreglo_listado->[$ind_ope]{'COTIZACION'}		= $arreglocomprobantes->[$x_comprobantes]{'COTIZACION'};
						$arreglo_listado->[$ind_ope]{'USU_CARGA'}		= $arreglocomprobantes->[$x_comprobantes]{'usu_carga'};
						
						
						$ind_ope++;
		}
		else {
			$listado_html .= "<tr>\n";
			my $estiloComp = "";
			my $v_aprob = "";
			my $motivo;	

			if ( $compaux->getProperty('ESTADO_AUT') eq 'R')
			{

				my $reclamoaux = Crm::Reclamo->new($conexionbd->conexion());
				$reclamoaux->setProperty('id_sucursal', 	$id_sucursal);
				$reclamoaux->setProperty('t_comp', 			$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				$reclamoaux->setProperty('n_comp', 			$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				$reclamoaux->setProperty('cod_provee',		$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				$datos_reclamo = $reclamoaux->getDatosReclamo();
				
				if ($datos_reclamo){
						$motivo = "Reclamo generado por ".$datos_reclamo->{'id_usuario'}."\nMotivo: ".$datos_reclamo->{'motivo'}." \nComentarios: ".$datos_reclamo->{'descripcion'}." ";
				}
				
			}

			if ( $forminput->getfield('estado_comp') ne 1 and $forminput->getfield('estado_comp') ne 2)
			{
			
				my $v_reclamo;
				
				if ( $compaux->getProperty('ESTADO_AUT') eq 'R'){
					$v_reclamo = 'Y';
				}else{
					$v_reclamo = 0;
				}
				
				
				if ($v_reclamo )
					{ 
					$estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;
					}
				else 	
					{ $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;}
					
				### Me fijo si ya está aprobado.
				if ( $compaux->getProperty('ESTADO_AUT') eq 'A')
				{
					$v_aprob = 1;
				}	
				$Std::Config::debugging_digikol->ShowOnDebug('Existe Reclamo: v_reclamo: -->' . $v_reclamo . " ...  <br>");	
				
				if (!$v_reclamo && !$v_aprob)
				{				
					#==== Checkbox para imprimir	
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','checkbox');
					$tag->setproperty('name','selectcomp');
					$tag->setproperty('value',$x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					my $atributos=undef;
					$atributos->{'maxlength'}='10';
					#$atributos->{'checked'}= 1;
					 
					$tag->setproperty('atributos',$atributos);
					$listado_html .= "<td>\n" ; 
					$listado_html .=$tag->gethtml();
					$listado_html .= "</td>\n" ; 
				 } else {
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','inhabsec');
					$tag->setproperty('value','');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					my $atributos=undef;
					$atributos->{'maxlength'}='10';
					#$atributos->{'checked'}= 1;
					 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					# $listado_html .= "<td>\n" ; 
					# $listado_html .=$tag->gethtml();
					# $listado_html .= "</td>\n" ; 
				 }	
			}	

			if ( $forminput->getfield('estado_comp') eq 1)
			{
					#==== Checkbox para imprimir	
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','checkbox');
					$tag->setproperty('name','selectcomp');
					$tag->setproperty('value',$x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					my $atributos=undef;
					$atributos->{'maxlength'}='10';
					#$atributos->{'checked'}= 1;
					 
					$tag->setproperty('atributos',$atributos);
					$listado_html .= "<td>\n" ; 
					$listado_html .=$tag->gethtml();
					$listado_html .= "</td>\n" ; 
			}	
			#==== Detalle de la Columna Nombre Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nombre_provee_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'} . '(' .
										$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'} . ')');
			my $atributos=undef;
			$atributos->{'size'}='600';
			$atributos->{'maxlength'}='600';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Tipo
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tipo_' . $x_comprobantes);
			$tag->setproperty('clasecss', $estiloComp);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
			my $atributos=undef;
			$atributos->{'title'}= $motivo;						 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			#==== Detalle de la Columna Nro.
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_' . $x_comprobantes);
			$tag->setproperty('clasecss',$estiloComp);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
			my $atributos=undef;
			$atributos->{'title'}= $motivo;						 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna tipo afip
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','t_afip_' . $x_comprobantes);
			$tag->setproperty('clasecss',$estiloComp);
			$tag->setproperty('content',$tipo_afip);
			my $atributos=undef;
			$atributos->{'title'}= $motivo;						 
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
				
			#==== Detalle de la Columna Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','operacio_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			#==== Detalle de la Columna Fecha Carga
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_INGRESO'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Cotización
			my $content="";
			my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
			$content=$numero->FormatoNumero('MONEDA',3);
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cotizacion_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Moneda
			my $moneda = "PESOS";
			if ( $arreglocomprobantes->[$x_comprobantes]{'MON_CTE'} eq '0' )
			{
				$moneda = "DOLARES";
			}
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','moneda_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$moneda);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			#==== Detalle de la Columna Unidades
			my $content="";
			my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
			$content=$numero->FormatoNumero('MONEDA');
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
				
			if ( $v_grupo ne 'dis' and $v_grupo ne 'admdis')
			{
				
				#==== Detalle de la Columna total
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'total'});
				$content=$numero->FormatoNumero('MONEDA');
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
					
				#==== Detalle de la Columna neto
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'neto'});
				$content=$numero->FormatoNumero('MONEDA');
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importene_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna exento
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'exento'});
				$content=$numero->FormatoNumero('MONEDA');
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeex_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			} else{
					
					if ($arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'N/D' or $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'NDI'){
						## Perc. IVA 
						#==== Detalle de la Columna neto
											
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','totaliva_' . $x_comprobantes);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', "-");
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
	
						#==== Detalle de la Columna Perc. IIBB
						
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','totaliibb_' . $x_comprobantes);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', "-");
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
					}else{
						## Perc. IVA 
						#==== Detalle de la Columna neto
						my $content="";
						my $numero = Std::Numero->new($compaux->getTotalIVA());
						$content=$numero->FormatoNumero('MONEDA');
					
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','totaliva_' . $x_comprobantes);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
	
						#==== Detalle de la Columna Perc. IIBB
						my $content="";
						my $numero = Std::Numero->new($compaux->getTotalIIBB());
						$content=$numero->FormatoNumero('MONEDA');
					
					
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','totaliibb_' . $x_comprobantes);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
					}

				}

				#==== Detalle de la Columna Usuario que cargó el comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','usu_carga_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'usu_carga'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();				
				
				#==== Detalle de la Columna usuario
				if ( $forminput->getfield('estado_comp') eq 2)
				{
					(my $usu_comp, my $fecha_comp) = &obtengoUsuarioComp(	$forminput->getfield('estado_comp'), 
														$id_sucursal, $arreglocomprobantes->[$x_comprobantes]{'T_COMP'}, 
														$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
														$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
					
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','usu_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$usu_comp);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','fecha_c' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$fecha_comp);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}elsif (  $forminput->getfield('estado_comp') eq 1)
				{
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','usu_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$datos_reclamo->{'id_usuario'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','motivo_c' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$datos_reclamo->{'motivo'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','fecha_c' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$datos_reclamo->{'fecha_reclamado'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

				}		

				#==== Detalle de la Columna Acciones
				my $compaux;
				my $nimg = 0;
				if ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'FAC' ) 
				{
					$compaux = Tango::Factura->new($conexionbd->conexion(),$id_sucursal, 
											$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				} elsif ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'N/C'  or $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'NCI') 
				{
					$compaux = Tango::NC->new($conexionbd->conexion(),$id_sucursal, 
											$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				} elsif ( $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'N/D'  or $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'NDI') 
				{
					$compaux = Tango::Cbte_CPA->new($conexionbd->conexion(),$id_sucursal, 
											$arreglocomprobantes->[$x_comprobantes]{'T_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'N_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				} 
				
				else {
					$nimg= 1;
				}
				my $content = "";
				if ( !$nimg )
				{
					$content = $compaux->getBotonera('', $permisos, $id_programa);
				}	
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Campo hidden cod_prove
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_nombre_provee_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden fecha_vto_comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_fecha_vto_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'FECHA_VTO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden cod_prove
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_provee_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden tipo de comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_t_comp_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;

				#==== Campo hidden nro de comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_n_comp_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_unidades_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe total
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_total_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'total'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				$Std::Config::debugging_digikol->ShowOnDebug('HIDDEN IMPORTE TO: ' . $arreglocomprobantes->[$x_comprobantes]{'total'} .  " <br>");
				
				#==== Campo hidden importe neto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_importene_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'neto'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe exento
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_importeex_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'exento'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden moneda
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_moneda_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'MON_CTE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden fecha_emis
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_fecha_emis_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_sector_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
			
				##$listado_html .= "</tr>\n";
		}		
	 } ## For de comprobantes.

    
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes antes de imprimir:  ' . $cantcomprobantes .  " <br>");	
	if ($cantcomprobantes eq  0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			if ( $forminput->getfield('salida') eq 'EX' ) {
				$pantalla = imprimoListadoCompPendExcel($arreglo_listado, $ind_ope, $estado_comp);
			}else{	
				$listado_html .= "</table>\n";
				$pantalla = $listado_html;
			}
		}	

	return ($cantcomprobantes, $pantalla);
}

sub obtengoUsuarioComp {
	
	my $estado_comp		= shift;
	my $id_sucursal		= shift;
	my $t_comp			= shift;
	my $n_comp			= shift;
	my $cod_provee		= shift;
	
	my $query	= ""; Std::Query->new($conexionbd->conexion());
	
	my $queryst	= "";
	my $usu 	= "";
	my $fechaa	= "";
	
	if ( $estado_comp eq 2 )  ## Aprobados
	{
		$query	= Std::Query->new($conexionbd->conexion());
		
		$queryst  =" SELECT usuario usu, CONVERT( varchar, fecha_modificacion, 105)  as fechaa, 
								CONVERT(varchar, fecha_modificacion, 108) as horaa";
		$queryst .=" FROM   isa_log_comp_modificaciones il";
		$queryst .=" WHERE id_sucursal 	= " . $id_sucursal ; 
		$queryst .="   AND t_comp 		= '" . $t_comp . "' " ; 
		$queryst .="   AND n_comp		= '" . $n_comp . "' " ; 
		$queryst .="   AND cod_provee 	= '" . $cod_provee . "' " ; 
		$queryst .="   AND movimiento 	= 'APROBADO' " ;
		$queryst .="   AND fecha_modificacion = (
							SELECT  MAX(fecha_modificacion)
							FROM  isa_log_comp_modificaciones il1
							WHERE il1.id_sucursal = il.id_sucursal
							AND il1.T_COMP = il.T_COMP
							AND il1.N_COMP = il.N_COMP
							AND il1.COD_PROVEE = il.COD_PROVEE
							AND il1.movimiento = il.movimiento
							GROUP BY id_sucursal, t_comp, n_comp, cod_provee, movimiento) ";
	} 
	# elsif ( $estado_comp eq 1 )  ## Reclamos
	# {
	
		# my $conexionbdRemCRM = Std::BD->conectoRemotoCRM();
		# $query	= Std::Query->new($conexionbdRemCRM->conexion());
	
		# $queryst  =" SELECT id_usuario usu, CONVERT(varchar, fecha_alta, 105)  as fechaa,
							# CONVERT(varchar, fecha_alta, 108) as horaa";
		# $queryst .=" FROM   comp_ComprobantesReclamados ";
		# $queryst .=" WHERE id_sucursal 	= " . $id_sucursal ; 
		# $queryst .="   AND t_comp 		= '" . $t_comp . "' " ; 
		# $queryst .="   AND n_comp		= '" . $n_comp . "' " ; 
		# $queryst .="   AND cod_provee 	= '" . $cod_provee . "' " ; 
		# $queryst .="   AND deleted 		= 0 " ; 
		# $queryst .="   AND procesado 	= 1 " ; 
		
	# }
	$Std::Config::debugging_digikol->ShowOnDebug('  consulta fecha:  ' . $queryst . '<br>');
	my $query_rec = $query->queryrecord($queryst);

	$usu 	= $query_rec->{'usu'};
	$fechaa	= $query_rec->{'fechaa'} . ' ' . $query_rec->{'horaa'};
	$Std::Config::debugging_digikol->ShowOnDebug('  fechaa:  ' . $fechaa . '<br>');
	return $usu, $fechaa;

}

sub imprimoListadoCompPendExcel {

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $estado_comp		= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ComprobantesPendientes_" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/ComprobantesPendientes.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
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
		$worksheet->set_header('&L&30Comprobantes ' . $estado_comp);
		
	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 38);
	    $worksheet->set_column(1, 1, 12);
		$worksheet->set_column(2, 2, 5);
		$worksheet->set_column(3, 3, 17);
		$worksheet->set_column(4, 4, 11);
	    $worksheet->set_column(5, 5, 12);
		$worksheet->set_column(6, 6, 12);
	    $worksheet->set_column(7, 7, 12);
		$worksheet->set_column(8, 8, 9);
		$worksheet->set_column(9, 9, 10);
		$worksheet->set_column(10, 10, 10);
		$worksheet->set_column(11, 11, 10);
		$worksheet->set_column(12, 12, 10);
		$worksheet->set_column(13, 13, 10);
		$worksheet->set_column(14, 14, 20);
		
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
		

		$worksheet->write($head_line, 0, 'PROVEEDOR', 		$header);
	    $worksheet->write($head_line, 1, 'COD_PROV', 		$header);
		$worksheet->write($head_line, 2, 'TIPO',			$header);
		$worksheet->write($head_line, 3, 'NRO.' , 			$header);
		$worksheet->write($head_line, 4, 'T_AFIP' , 		$header);
	    $worksheet->write($head_line, 5, 'FECHA_EMIS', 		$header);
		$worksheet->write($head_line, 6, 'OPERACION', 		$header);
		$worksheet->write($head_line, 7, 'FECHA_REG.', 		$header);
		$worksheet->write($head_line, 8, 'COTIZ.',			$f_price_head);			
		$worksheet->write($head_line, 9, 'MONEDA',			$header);		
		$worksheet->write($head_line, 10, 'USD',			$f_price_head);		
		$worksheet->write($head_line, 11, 'TOTAL $',		$f_price_head);		
		$worksheet->write($head_line, 12, 'NETO',			$f_price_head);		
		$worksheet->write($head_line, 13, 'EXENTO',			$f_price_head);		
		$worksheet->write($head_line, 14, 'USUARIO_CARGA',	$header);		
			
		
				
		
		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'COD_PROVEE'}, 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'T_COMP'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'N_COMP'},    	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'T_AFIP'},    	$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'},  	$f_date);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'COD_CLASIF'},   $f_text); 
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'FECHA_REGISTRO'}, 		$f_text); 
		$moneda = "PESOS"; 
		if ($arreglo_listado->[$x_operaciones]{'MON_CTE'} eq "0" ) {
			$moneda = "DOLARES"; 
		}		
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'COTIZACION'}, 	$f_price); 
		$worksheet->write($rec_line, 9, $moneda, 	  										$f_text); 
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'UNIDADES'}, 	$f_price); 
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'total'}, 	  	$f_price); 
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'neto'}, 	  	$f_price); 
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'exento'}, 	  	$f_price); 
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'USU_CARGA'},  	$f_text); 
		
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_aprobaciones.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	$combotipo->addopcion(' ','Todas');
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	$combotipo->addopcion('N/D','Notas de Débito');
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
