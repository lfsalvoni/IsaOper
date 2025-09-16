#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::Recibo;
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
use Ope::Sucursal;
use Ope::Cliente;
use Ope::Documento;
use Ope::Prestador;
use Ope::Articulo;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="aplicar_vtas";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("operacion");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $t_comp				= $param->getparam("t_comp");
my $nro_comp			= $param->getparam("nro_comp");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "select";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);

exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;

	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "select")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formaplicarvtas);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			#==== Campo Puerto
			($camposform->{'id_sucursal'},$camposform->{'comprobantes'},$camposform->{'script_combos'})= 
										&armoComboSucursalesComprobantes("" ,"", $usuario->getProperty('id_usuario'));
			
			#my $v_combo_comprobantes	= &ArmoComboComprobantes();

			my $v_combo_operaciones		= &ArmoComboOperaciones();

			#$camposform->{'comprobantes'}  	  =  $v_combo_comprobantes->gethtml('N', '', 'value', 'asc');
			$camposform->{'operaciones'}      =  $v_combo_operaciones->gethtml('Y', '', 'value', 'desc');

			#Imagen
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_imagen');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_imagen'}	= $campoaux->gethtml();
			
			#==== Descarte
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','descarte');
			$campoaux->setproperty('value','S');
			my $atributos=undef;
			$atributos->{'onclick'}='inhabilito_operacion(this);';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'descarte'}	= $campoaux->gethtml();

			$camposform->{'txt_errores'}	= $txt_errores;

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Aplicar Comprobante');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiaplicar_vtas . "?action=aplicar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "desaplicar")
		{
			#Grabo la desaplicación
			my $errores="";

			my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion(),$id_sucursal_input, $t_comp, $nro_comp);
			my $errores .= $obj_recibo->DesAplico();			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la desaplicación del comprobante:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para ir a la pantalla de aplicación de Comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}
			else
				{
				 $pantalla = "El comprobante se ha desaplicado con éxito.";
				 $pantalla .= "<br><br>Para ir a la pantalla de aplicación de Comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				 if ($id_operacion_input)
				 	{$pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_input . "\">Click Aquí</a>";}				 		
				}				
		}
	elsif ($action eq "aplicar")
		{
			#Grabo la aplicación
			my $errores="";

			(my $v_id_sucursal, my $v_tcomp, my $v_ncomp) =  split('\.', $forminput->getfield('comprobantes' ));
			$Std::Config::debugging_digikol->ShowOnDebug('Sucursal -> ' . $v_id_sucursal . 'tipo -> ' . $v_tcomp . ' nro: ' . $v_ncomp . "<br> ");             
			my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion(),  $v_id_sucursal, $v_tcomp, $v_ncomp);
			
			if ( $forminput->getfield('id_imagen'))
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Reviso imagen ' . $forminput->getfield('id_imagen') . "<br> ");    	
				my $verif_imagen = $obj_recibo->RevisoDupImagen($forminput->getfield('id_imagen'));
				$Std::Config::debugging_digikol->ShowOnDebug('IMAGEN VERIFICADA -> ' . $verif_imagen ."<br> ");    
				if ( $verif_imagen eq "Y")
				{
					$errores .= "La imagen ya fue cargada anteriomente...revisar <br>";
				}
			}	
			if ($forminput->getfield('descarte') eq "S")
			{
					if (!$errores)
					{
						  $errores .= $obj_recibo->Descarto($usuario->getcampo('id_usuario'));
					}	  
					if ($errores)
						{
						 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante el descarte del comprobante:<br><br>" . $errores;
						 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
						}
					else
						{
						 $pantalla = "El Comprobante se ha descartado con éxito.";
						 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
						}				
			}
			else
				{
					if ( $forminput->getfield('id_imagen'))
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Reviso imagen ' . 
												$forminput->getfield('id_imagen') . "<br> ");    	
						my $obj_documento = Ope::Documento->new($conexionbd->conexion());
						$obj_documento->setProperty('id_sucursal', $v_id_sucursal);
						if ( !$obj_documento->existeArchivoImagen($forminput->getfield('id_imagen')))
						{		
							$errores .="<br> La imagen no fue escaneada.. <br>";
						}
						
					 }else{
					    ## No se cargó imagen
						###$errores .= "Por favor cargar la imagen del recibo <br>";
						if ( $v_tcomp eq 'REC')
						{
							$errores .= "Por favor cargar la imagen del recibo <br>";
						}
						
					}	
					if ( !$forminput->getfield('id_operacion') )
					{
						$errores .= "No se elegió operación para aplicar comprobante.. <br>";
					}
					if (!$errores)
					{
						$errores .= $obj_recibo->Aplico($forminput->getfield('id_operacion'), 
													$forminput->getfield('id_imagen'),
													$usuario->getcampo('id_usuario'));
					}								
					if ($errores)
					{
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la aplicación del Comprobante:<br><br>" . $errores;
							$pantalla .= "<br><br>Para volver a la pantalla de aplicación de comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
						}
					else
						{
						 $pantalla = "El comprobante se ha aplicado con éxito.";
						 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
						 $pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $forminput->getfield('id_operacion') . "\">Click Aquí</a>";							
						}				
				}					
		}
	elsif ($action eq "descartar")
		{
			#Grabo el Descarte
			my $errores="";

			my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion(),$id_sucursal_input, $t_comp, $nro_comp);
			my $errores .= $obj_recibo->Descarto($usuario->getcampo('id_usuario'),
												 $forminput->getfield('id_imagen'));
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante el descarte del comprobante:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de Comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}
			else
				{
				 $pantalla = "El comprobante se ha descartado con éxito.";
				 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de Comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}				
		}
	elsif ($action eq "rehabilitar")
		{
			#Grabo la rehabilitación
			my $errores="";

			my $obj_recibo	= Tango::Recibo->new($conexionbd->conexion(),$id_sucursal_input, $t_comp, $nro_comp);
			my $errores .= $obj_recibo->Rehabilito();
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la rehabilitación del comprobante:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de recibos <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}
			else
				{
				 $pantalla = "El comprobante se ha rehabilitado con éxito.";
				 $pantalla .= "<br><br>Para volver a la pantalla de aplicación de comprobantes <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}				
		}
	else
		{$pantalla = "Acción Inválida";}

	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Aplicar Comprobantes');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


sub ValidoInput() {
	my $conexiondb		= shift;
	my $nextaction		= shift;

	my $txt_errores="";

	if ($nextaction eq "select")
		{
		 $nextaction = 'select';
		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "aplicar")
		{
		 if (!$forminput->getfield('comprobantes'))
			 	{
				 $txt_errores .= "Debe Seleccionar un Comprobante.<br>\n";
				 $nextaction = 'select';
			 	}

		 if (!$forminput->getfield('descarte') && !$forminput->getfield('id_operacion'))
			 	{
				 $txt_errores .= "Debe seleccionar una operación o indicar que se descarte el Comprobante.<br>\n";
				 $nextaction = 'select';
			 	}
		}

   return $nextaction, $txt_errores;   
}

sub armoComboSucursalesComprobantes {
	
	my $sucursal_selected		= shift;
	my $comprobante_selected	= shift;
	my $id_usuario				= shift;
	
	

	#===== SUCURSALES

    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";


	
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_java="";
	my $txt_combocomprobantes="";

	##===== Inicializo Combos
	$txt_combosucursales    .="<SELECT name=\"id_sucursal\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combocomprobantes	.="<SELECT name=\"comprobantes\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document.aplicacion.id_sucursal.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$comprobante_selected)
		   			 	{$txt_combocomprobantes.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_combocomprobantes.="<option value=\"0\"> </option>\n";}
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">
										" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new($conexionbd->conexion());
			my $fechaaux = Std::Fecha->new();	
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    		    
			my $queryst="";
			$queryst.="SELECT ";
			$queryst.="   " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . " as id_sucursal,";
			$queryst.="  recibos.TCOMP_IN_V, ";
			$queryst.="  recibos.T_COMP, ";
			$queryst.="  recibos.N_COMP, ";
			$queryst.="  recibos.UNIDADES, ";
			$queryst.=   $fechaaux->getSqlServerSelect('recibos.FECHA_EMIS', 'FECHA_EMIS') . ", ";
			$queryst.="  recibos.COD_CLIENT, ";
			$queryst.="  recibos.COD_CLASIF, ";
			$queryst.="  replace(cli.RAZON_SOCI, '\"' , '' ) as desc_cliente";
			$queryst.=" FROM ";
			$queryst.="  "  . $base . "." . $schema . "." . $Tango::Config::tablarecibos . " recibos, ";
			$queryst.="  "  . $base . "." . $schema . "." . $Tango::Config::tablaclientes . " cli";
			$queryst.=" WHERE TCOMP_IN_V	 = '" . $Tango::Config::tipo_comp_recibo . "' ";
			$queryst.="   AND COD_CLASIF	 	!= ''";
			$queryst.="   AND recibos.COD_CLIENT = cli.COD_CLIENT";
			$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_aplicados ";
			$queryst.="   					WHERE recibos.N_COMP = isa_comprobantes_aplicados.nro_comp COLLATE  Latin1_General_BIN ";
			$queryst.="   					  AND isa_comprobantes_aplicados.id_sucursal = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$queryst.="   					  AND isa_comprobantes_aplicados.tcomp_in_v = '" . $Tango::Config::tipo_comp_recibo . "' ";
			$queryst.="   					  AND isa_comprobantes_aplicados.t_comp = '" . $Tango::Config::tipo_comp_rec . "') ";
			$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_descartados ";
			$queryst.="   					WHERE recibos.N_COMP = isa_comprobantes_descartados.nro_comp  COLLATE  Latin1_General_BIN ";
			$queryst.="   					  AND isa_comprobantes_descartados.id_sucursal = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$queryst.="   					  AND isa_comprobantes_descartados.tcomp_in_v = '" . $Tango::Config::tipo_comp_recibo . "' ";
			$queryst.="   					  AND isa_comprobantes_descartados.t_comp = '" . $Tango::Config::tipo_comp_rec . "') ";
	## Hago un union para traer las NCIs.
			$queryst.="UNION ";
			$queryst.="SELECT ";
			$queryst.="   " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . " as id_sucursal, ";
			$queryst.="   recibos.TCOMP_IN_V, ";
			$queryst.="   recibos.T_COMP, ";
			$queryst.="   recibos.N_COMP, ";
			$queryst.="   recibos.UNIDADES, ";
			$queryst.= $fechaaux->getSqlServerSelect(' recibos.FECHA_EMIS', 'FECHA_EMIS') . ", ";
			$queryst.="  recibos.COD_CLIENT, ";
			$queryst.="  recibos.COD_CLASIF, ";
			$queryst.="   replace(cli.RAZON_SOCI, '\"' , '' )  as desc_cliente";
			$queryst.=" FROM ";
			$queryst.="  "  . $base . "." . $schema . "." . $Tango::Config::tablarecibos . " recibos, ";
			$queryst.="  "  . $base . "." . $schema . "." . $Tango::Config::tablaclientes . " cli";
			$queryst.=" WHERE TCOMP_IN_V	= '" . $Tango::Config::tipo_comp_cc	 . "' ";
			$queryst.="   AND T_COMP	 	= '" . $Tango::Config::tipo_comp_nci . "' ";
			$queryst.="   AND recibos.COD_CLASIF	 	!= ''";
			$queryst.="   AND recibos.COD_CLIENT = cli.COD_CLIENT";
			$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_aplicados ";
			$queryst.="   					WHERE recibos.N_COMP = isa_comprobantes_aplicados.nro_comp COLLATE  Latin1_General_BIN ";
			$queryst.="   					  AND isa_comprobantes_aplicados.id_sucursal = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$queryst.="   					  AND isa_comprobantes_aplicados.tcomp_in_v = '" . $Tango::Config::tipo_comp_cc . "' ";
			$queryst.="						  AND isa_comprobantes_aplicados.t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
			$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_descartados ";
			$queryst.="   					WHERE recibos.N_COMP = isa_comprobantes_descartados.nro_comp COLLATE  Latin1_General_BIN ";
			$queryst.="   					  AND isa_comprobantes_descartados.id_sucursal = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$queryst.="   					  AND isa_comprobantes_descartados.tcomp_in_v = '" . $Tango::Config::tipo_comp_cc . "' ";
			$queryst.="						  AND isa_comprobantes_descartados.t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
	##$queryst.=" ORDER BY isa_recibos_tango.N_COMP ";
	$queryst.=" ORDER BY desc_cliente ";

	$Std::Config::debugging_digikol->ShowOnDebug('QUERY comprobantes: ' . $queryst . '  <br>');  
	$query->querymultiple($queryst);
		        
	my $filas_items=$query->getfilas();
	my $cantfilas_items=$query->getcantfilas();

	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
	for (my $indice_comprobantes=0; $indice_comprobantes<$cantfilas_items; $indice_comprobantes++) {
			
				my $numero = Std::Numero->new($filas_items->[$indice_comprobantes]{'UNIDADES'} );	
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 ###$Std::Config::debugging_digikol->ShowOnDebug('Query Items: ' . $filas_items->[$indice_comprobantes]{'id_item'} . " eq " . $item_selected  . "<br>");
    	    		 if ($filas_items->[$indice_comprobantes]{'id_sucursal'} . "." . 
									$filas_items->[$indice_comprobantes]{'T_COMP'} . "." .
									$filas_items->[$indice_comprobantes]{'N_COMP'} eq $comprobante_selected)
        			 {
													
								$txt_combocomprobantes.="<option value=\"" . 
									$filas_items->[$indice_comprobantes]{'id_sucursal'} . "." .
									$filas_items->[$indice_comprobantes]{'T_COMP'} . "." .
									$filas_items->[$indice_comprobantes]{'N_COMP'} .  "\" selected>" .	$filas_items->[$indice_comprobantes]{'id_sucursal'} . " - " .
																										$filas_items->[$indice_comprobantes]{'desc_cliente'} . " - " .
																										$filas_items->[$indice_comprobantes]{'T_COMP'} . " - " .	
																										$filas_items->[$indice_comprobantes]{'N_COMP'} . " - " .
																										$numero->FormatoNumero('MONEDA') . " - " .
																										$filas_items->[$indice_comprobantes]{'COD_CLASIF'} . " - " .
																										$filas_items->[$indice_comprobantes]{'FECHA_EMIS'} .  " ". &chequeoCompRec($base,$schema,$filas_items->[$indice_comprobantes]{'N_COMP'}) . "</option>\n";
					 }
        			 else
	        			{$txt_combocomprobantes.="<option value=\"" . 
									$filas_items->[$indice_comprobantes]{'id_sucursal'} . "." .
									$filas_items->[$indice_comprobantes]{'T_COMP'} . "." .
									$filas_items->[$indice_comprobantes]{'N_COMP'} . "\">".	$filas_items->[$indice_comprobantes]{'id_sucursal'} . " - " .
																							$filas_items->[$indice_comprobantes]{'desc_cliente'} . " - " .	
																							$filas_items->[$indice_comprobantes]{'T_COMP'} . " - " .	
																							$filas_items->[$indice_comprobantes]{'N_COMP'} . " - " .
																							$numero->FormatoNumero('MONEDA') . " - " .
																							$filas_items->[$indice_comprobantes]{'COD_CLASIF'} . " - " .
																							$filas_items->[$indice_comprobantes]{'FECHA_EMIS'} . " ". &chequeoCompRec($base,$schema,$filas_items->[$indice_comprobantes]{'N_COMP'}) .  "</option>\n";
						}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_comprobantes+1]=new Option(\"" . 
									$filas_items->[$indice_comprobantes]{'id_sucursal'} . " - " .
									$filas_items->[$indice_comprobantes]{'desc_cliente'} . " - " .
									$filas_items->[$indice_comprobantes]{'T_COMP'} . " - " .	
									$filas_items->[$indice_comprobantes]{'N_COMP'} . " - " .
									$numero->FormatoNumero('MONEDA') . " - " .
									$filas_items->[$indice_comprobantes]{'COD_CLASIF'} . " - " .
									$filas_items->[$indice_comprobantes]{'FECHA_EMIS'}. " ". &chequeoCompRec($base,$schema,$filas_items->[$indice_comprobantes]{'N_COMP'}) .   "  " ."\",\"" . 
									$filas_items->[$indice_comprobantes]{'id_sucursal'} . "." .
									$filas_items->[$indice_comprobantes]{'T_COMP'} . "." .
									$filas_items->[$indice_comprobantes]{'N_COMP'} .
									"\")\n";
		    }
    }
	
	
	$txt_combosucursales.="</SELECT>\n";
	$txt_combocomprobantes.="</SELECT>\n";

	$txt_java.="var temp=document.aplicacion.comprobantes\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<group[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursales, $txt_combocomprobantes,  $txt_java);
}

sub chequeoCompRec {

	my $base		= shift;
	my $schema		= shift;
	my $n_comp 		= shift;
	
    my $query = Std::Query->new($conexionbd->conexion());
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    cod_articu ";
	$query_stmt .= " FROM "  . $base . "." . $schema . "." . $Tango::Config::tabla_lineas_comprobantes . " ";
	$query_stmt .= " WHERE n_comp = '" . $n_comp ."' and t_comp = 'NCI' and cod_articu = 'REC'  ";


	my $query_rec = $query->queryrecord($query_stmt);
	
	my $cod_articu;
	
	if ($query_rec->{'cod_articu'}){
		$cod_articu = "(".$query_rec->{'cod_articu'}.")";
	}
	return $cod_articu;
}

sub ArmoComboComprobantes {

   
    my $fechaaux = Std::Fecha->new();
	#===========================================
	# Traigo Comprobantes de Tango
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  isa_recibos_tango.TCOMP_IN_V, ";
	$queryst.="  isa_recibos_tango.T_COMP, ";
	$queryst.="  isa_recibos_tango.N_COMP, ";
	$queryst.="  isa_recibos_tango.UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_recibos_tango.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="  isa_recibos_tango.COD_CLIENT, ";
	$queryst.="  isa_recibos_tango.COD_CLASIF, ";
	$queryst.="  isa_clientes_tango.desc_cliente ";
	$queryst.=" FROM ";
	$queryst.="  isa_recibos_tango, ";
	$queryst.="  isa_clientes_tango ";
	$queryst.=" WHERE TCOMP_IN_V	 = '" . $Tango::Config::tipo_comp_recibo . "' ";
	$queryst.="   AND COD_CLASIF	 	!= ''";
	#$queryst.="   AND year(isa_recibos_tango.FECHA_EMIS) = " . $obj_fecha->getAnio();
	$queryst.="   AND isa_recibos_tango.COD_CLIENT = isa_clientes_tango.COD_CLIENT";
	$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_aplicados ";
	$queryst.="   					WHERE isa_recibos_tango.N_COMP = isa_comprobantes_aplicados.nro_comp ";
	$queryst.="   					  AND isa_comprobantes_aplicados.tcomp_in_v = '" . $Tango::Config::tipo_comp_recibo . "' ";
	$queryst.="   					  AND isa_comprobantes_aplicados.t_comp = '" . $Tango::Config::tipo_comp_rec . "') ";
	$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_descartados ";
	$queryst.="   					WHERE isa_recibos_tango.N_COMP = isa_comprobantes_descartados.nro_comp ";
	$queryst.="   					  AND isa_comprobantes_descartados.tcomp_in_v = '" . $Tango::Config::tipo_comp_recibo . "' ";
	$queryst.="   					  AND isa_comprobantes_descartados.t_comp = '" . $Tango::Config::tipo_comp_rec . "') ";
	## Hago un union para traer las NCIs.
	$queryst.="UNION ";
	$queryst.="SELECT ";
	$queryst.="  isa_recibos_tango.TCOMP_IN_V, ";
	$queryst.="  isa_recibos_tango.T_COMP, ";
	$queryst.="  isa_recibos_tango.N_COMP, ";
	$queryst.="  isa_recibos_tango.UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_recibos_tango.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="  isa_recibos_tango.COD_CLIENT, ";
	$queryst.="  isa_recibos_tango.COD_CLASIF, ";
	$queryst.="  isa_clientes_tango.desc_cliente ";
	$queryst.=" FROM ";
	$queryst.="  isa_recibos_tango, ";
	$queryst.="  isa_clientes_tango ";
	$queryst.=" WHERE TCOMP_IN_V	= '" . $Tango::Config::tipo_comp_cc	 . "' ";
	$queryst.="   AND T_COMP	 	= '" . $Tango::Config::tipo_comp_nci . "' ";
	##$queryst.="   AND COD_CLASIF	 	!= ''";
	#$queryst.="   AND year(isa_recibos_tango.FECHA_EMIS) = " . $obj_fecha->getAnio();
	$queryst.="   AND isa_recibos_tango.COD_CLIENT = isa_clientes_tango.COD_CLIENT";
	$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_aplicados ";
	$queryst.="   					WHERE isa_recibos_tango.N_COMP = isa_comprobantes_aplicados.nro_comp ";
	$queryst.="   					  AND isa_comprobantes_aplicados.tcomp_in_v = '" . $Tango::Config::tipo_comp_cc . "' ";
	$queryst.="						  AND isa_comprobantes_aplicados.t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
	$queryst.="   AND NOT EXISTS (SELECT * FROM isa_comprobantes_descartados ";
	$queryst.="   					WHERE isa_recibos_tango.N_COMP = isa_comprobantes_descartados.nro_comp ";
	$queryst.="   					  AND isa_comprobantes_descartados.tcomp_in_v = '" . $Tango::Config::tipo_comp_cc . "' ";
	$queryst.="						  AND isa_comprobantes_descartados.t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
	##$queryst.=" ORDER BY isa_recibos_tango.N_COMP ";
	$queryst.=" ORDER BY isa_clientes_tango.desc_cliente ";

    $Std::Config::debugging_digikol->ShowOnDebug('Sentencia sql :  -> ' . $queryst . "<br> ");
	my $querycomp	= Std::Query->new($conexionbd->conexion());
	$querycomp->querymultiple($queryst);
	my $arreglocomp	= $querycomp->getfilas();
	my $cantcomp   	= $querycomp->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('comprobante');

    for (my $x_comp=0; $x_comp<$cantcomp; $x_comp++)
	 {
		my $numero = Std::Numero->new($arreglocomp->[$x_comp]{'UNIDADES'});
	 	
		##$combotipo->addopcion($arreglocomp->[$x_comp]{'N_COMP'},$arreglocomp->[$x_comp]{'N_COMP'} . " - " . $numero->FormatoNumero('MONEDA') . " - " . $arreglocomp->[$x_comp]{'desc_cliente'});
		$combotipo->addopcion($arreglocomp->[$x_comp]{'T_COMP'} . "." . $arreglocomp->[$x_comp]{'N_COMP'},
								$arreglocomp->[$x_comp]{'desc_cliente'} . " - " . 
								$arreglocomp->[$x_comp]{'T_COMP'} 	. " - " . 
								$arreglocomp->[$x_comp]{'N_COMP'} 	. " - " . 
								$numero->FormatoNumero('MONEDA')  	. " - " .
								$arreglocomp->[$x_comp]{'COD_CLASIF'} 	. " - " .
								$arreglocomp->[$x_comp]{'FECHA_EMIS'});
		##$combotipo->addopcion($x_comp,$arreglocomp->[$x_comp]{'desc_cliente'} . " - " . $arreglocomp->[$x_comp]{'N_COMP'} . " - " . $numero->FormatoNumero('MONEDA'));
	 }

	return $combotipo;
}


sub ArmoComboOperaciones {

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE 1=1 " ;
	$queryst.="  AND isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.id_estado	IN ('NO','OC','CU','SB','CE') ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC ";


	$Std::Config::debugging_digikol->ShowOnDebug('Sentencia aplicarventas combo operaciones :  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_operacion');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
	 
		my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),$arreglooperacion->[$x_operacion]{'id_sucursal'} ,$arreglooperacion->[$x_operacion]{'id_cliente'});
		

		$Std::Config::debugging_digikol->ShowOnDebug('arreglooperacion :  -> ' . $arreglooperacion->[$x_operacion]{'id_operacion'} . " - " .
							$arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . 
							$obj_cliente->getProperty('descripcion') . " - " . 
							$arreglooperacion->[$x_operacion]{'nombre_buque'} . "<br> ");		
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},$arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . $obj_cliente->getProperty('descripcion') . " - " . $arreglooperacion->[$x_operacion]{'nombre_buque'});
	 }

	return $combotipo;
}

1;