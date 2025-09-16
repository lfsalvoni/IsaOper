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
use Ope::Prestador;
use Ope::Sucursal;
use Ope::Articulo;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="precios";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_sucursal_input	=  $param->getparam("id_sucursal");
my $proveedor_input		= $param->getparam("proveedor");
my $articulo_input		= $param->getparam("articulo");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "select";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
if ($forminput->getfield('id_sucursal'))
	{
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal input: ' .$forminput->getfield('id_sucursal'). '  <br>'); 
	$id_sucursal_input = $forminput->getfield('id_sucursal');}
	
if ($forminput->getfield('proveedor'))
	{
		$Std::Config::debugging_digikol->ShowOnDebug('Proveedor input: ' .$forminput->getfield('proveedor') . '  <br>'); 
		$proveedor_input = $forminput->getfield('proveedor');}

if ($forminput->getfield('articulo'))
	{$articulo_input = $forminput->getfield('articulo');}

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

			$tempform->setruta($Ope::Config::formprecios);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal')); 
			#==== Campo sucursal
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalesProveedores($forminput->getfield('id_sucursal'),
										$forminput->getfield('proveedor'),
										'id_sucursal', 
										'proveedor', 
										'precios',
										$usuario->getProperty('id_usuario'));
			# my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', $Tango::Config::tablaproveedores , $Tango::Config::campo_id_proveedor , $Tango::Config::campo_desc_proveedor, $proveedor_input,'','');
			# $camposform->{'proveedor'}= "Proveedor: " . $v_combo_proveedores->gethtml('N');
			
			
			$camposform->{'articulo'}= '';
			$camposform->{'tabla'}= '';

			$camposform->{'txt_errores'}	= $txt_errores;

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Seleccionar Proveedor');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiprecios . "?action=articulos";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "articulos")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formprecios);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkproveedor');
			$linktag->setproperty('href', $Ope::Config::cgiprecios . "?action=select");
			$linktag->setproperty('content','(Seleccionar otro proveedor)');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$id_sucursal_input);
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);
			$camposform->{'id_sucursal'}= $campoaux->gethtml() . "Sucursal: " . $sucursal_aux->getProperty('nombre_sucursal');
			
			my $v_combo_articulos	= &ArmoComboArticulos($id_sucursal_input, $proveedor_input);

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','proveedor');
			$campoaux->setproperty('value',$proveedor_input);

			my $obj_proveedor = Ope::Prestador->new($conexionbd->conexion(),$id_sucursal_input, $proveedor_input);

			$camposform->{'proveedor'} = $campoaux->gethtml() . "Proveedor: " . $obj_proveedor->getProperty('descripcion') .  " " . $linktag->gethtml();
			$camposform->{'articulo'}  = "Artículo: " . $v_combo_articulos->gethtml('N', '', 'value', 'asc');

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Agregar Artículo');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'tabla'} = &PreparoTablaArticulos($id_sucursal_input, $proveedor_input);

			$camposform->{'action_form'}	= $Ope::Config::cgiprecios . "?action=edit";
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'script_combos'}	= "" ;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "edit")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formprecios);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkproveedor');
			$linktag->setproperty('href', $Ope::Config::cgiprecios . "?action=select");
			$linktag->setproperty('content','(Seleccionar otro proveedor)');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $linkarttag = Std::HTMLObject->new();
			$linkarttag->setproperty('tipo', 'link');
			$linkarttag->setproperty('name', 'linkarticulo');
			$linkarttag->setproperty('href', $Ope::Config::cgiprecios . "?action=articulos&proveedor=" . 
											$proveedor_input . "&id_sucursal=" .  $id_sucursal_input . " ");
			$linkarttag->setproperty('content','(Seleccionar otro artículo)');
			my $atributos=undef;
			$linkarttag->setproperty('atributos',$atributos);

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$id_sucursal_input);
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input);
			$camposform->{'id_sucursal'}= $campoaux->gethtml() . "Sucursal: " . $sucursal_aux->getProperty('nombre_sucursal');
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','proveedor');
			$campoaux->setproperty('value',$proveedor_input);

			my $obj_proveedor = Ope::Prestador->new($conexionbd->conexion(),$id_sucursal_input, $proveedor_input);
			$camposform->{'proveedor'} = $campoaux->gethtml() . "Proveedor: " . $obj_proveedor->getProperty('descripcion') .  " " . $linktag->gethtml();

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','articulo');
			$campoaux->setproperty('value',$articulo_input);

			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(),$id_sucursal_input, $articulo_input);

			$camposform->{'articulo'} = $campoaux->gethtml() . "Articulo: " . $obj_articulo->getProperty('descripcion') . " " . $linkarttag->gethtml();

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'script_combos'}	= "";
			($camposform->{'tabla'}, my $validacionespuertos) = &ArmoTablaPuertos($id_sucursal_input, $proveedor_input, $obj_articulo, $txt_errores);

			$validaciones.=$validacionespuertos;

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Servicios y Precios');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiprecios . "?action=update";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "update")
		{
			#Grabo precios y servicios por Default
			my $obj_proveedor = Ope::Prestador->new($conexionbd->conexion(),$id_sucursal_input, $proveedor_input);
			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $forminput->getfield('articulo'));

			$obj_proveedor->resetPrestaciones($forminput->getfield('articulo'));

			if ($obj_articulo->dependeDelPuerto())
				{
					$Std::Config::debugging_digikol->ShowOnDebug('El articulo depende del puerto  <br>'); 
					#Grabo los puertos de la Prestacion
					my $querypuertos= Std::Query->new($conexionbd->conexion());
					$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");
					my $arreglopuertos	= $querypuertos->getfilas();
					my $cantpuertos   	= $querypuertos->getcantfilas();

				    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
					 {
					 	my $id_puerto	= $arreglopuertos->[$x_puertos]{'id_puerto'};
					 	my $desc_puerto	= $arreglopuertos->[$x_puertos]{'descripcion'};
						$Std::Config::debugging_digikol->ShowOnDebug('Precio: ' . 
														$forminput->getfield('precio_' . $id_puerto) . 
														'<br>'); 
					 	my $precio		= $forminput->getfield('precio_' . $id_puerto);
					 	my $default		= $forminput->getfield('default_' . $id_puerto);

						if ( $obj_articulo->precioPorSistema())
						{
							$Std::Config::debugging_digikol->ShowOnDebug('Articulo x sistema . Checkbox!-->: ' . 
														$forminput->getfield('checkpuerto') . 
														'<br>'); 
							if ( $forminput->getfield('checkpuerto') ne '' ) 
							{
								my $cb_checkpuerto =  $forminput->getfield('checkpuerto');
								my $x_registro = -1;
													
								foreach $x_registro (split(',', $cb_checkpuerto)) {
									$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
									if ( $x_registro eq $x_puertos ) 
									{
										$obj_proveedor->graboPrestacion($articulo_input,$id_puerto,$precio,$default);
									}	
								}
							}
						} else {		
						if (($precio ne '') || ($precio eq '0.00'))
							{$obj_proveedor->graboPrestacion($articulo_input,$id_puerto,$precio,$default);}
						}	
					 }
				}
			else
				{
				 	my $id_puerto	= 'GEN';
				 	my $precio		= $forminput->getfield('precio_' . $id_puerto);
					##my $bonificacion= $forminput->getfield('bonificacion_' . $id_puerto);
				 	my $default		= $forminput->getfield('default_' . $id_puerto);
					$obj_proveedor->graboPrestacion($articulo_input,$id_puerto,$precio,$default);
				}

			my $linkarttag = Std::HTMLObject->new();
			$linkarttag->setproperty('tipo', 'link');
			$linkarttag->setproperty('name', 'linkarticulo');
			$linkarttag->setproperty('href', $Ope::Config::cgiprecios . "?action=articulos&id_sucursal=" . 
															$id_sucursal_input . "&proveedor=" . 
															$proveedor_input . "");
			$linkarttag->setproperty('content','Click Aquí');
			my $atributos=undef;
			$linkarttag->setproperty('atributos',$atributos);

			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Los servicios se han actualizado con éxito.<br><br>Para continuar " . $linkarttag->gethtml() . "</span>";
		}
	elsif ($action eq "delete")
		{
			#Grabo precios y servicios por Default
			$Std::Config::debugging_digikol->ShowOnDebug('En Delete: ' . $id_sucursal_input. '  <br>'); 
			$Std::Config::debugging_digikol->ShowOnDebug('En Delete: ' . $proveedor_input. '  <br>'); 
			my $obj_proveedor = Ope::Prestador->new($conexionbd->conexion(),$id_sucursal_input, $proveedor_input);
			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(),$id_sucursal_input, $articulo_input);

			$obj_proveedor->resetPrestaciones($articulo_input);

			my $linkarttag = Std::HTMLObject->new();
			$linkarttag->setproperty('tipo', 'link');
			$linkarttag->setproperty('name', 'linkarticulo');
			$linkarttag->setproperty('href', $Ope::Config::cgiprecios . "?action=articulos&id_sucursal=" . $id_sucursal_input 
																		. "&proveedor=". $proveedor_input . "");
			
			$linkarttag->setproperty('content','Click Aquí');
			my $atributos=undef;
			$linkarttag->setproperty('atributos',$atributos);
			$Std::Config::debugging_digikol->ShowOnDebug('Link: ' . $linkarttag->gethtml(). '  <br>'); 
			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Las prestación se ha eliminado con éxito.<br><br>Para continuar " . $linkarttag->gethtml() . "</span>";
		}
	else
		{my $pantalla = "Acción Inválida";}

	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Prestaciones');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub armoComboSucursalesProveedores
{
	my $sucursal_selected		= shift;
	my $proveedor_selected		= shift;
	
	#===== SUCURSALES

    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales  "; 
    $query_stmt   .= " ORDER BY nombre_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('QUERY SUCURSALES: ' . $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_java="";
	my $txt_comboproveedores="";

	##===== Inicializo Combos
	$txt_combosucursales	.="<SELECT name=\"id_sucursal\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_comboproveedores	.="<SELECT name=\"proveedor\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document.precios.id_sucursal.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$proveedor_selected)
		   			 	{$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboproveedores.="<option value=\"0\"> </option>\n";}
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">
										" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new($conexionbd->conexion());
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    my $query_stmt  = "";
			
		    $query_stmt   = "SELECT *, NOM_PROVEE + ' (' + COD_PROVEE COLLATE Modern_Spanish_CI_AI + ')' as desc_proveedor "; 
		    $query_stmt   .= " FROM " . $base . "." . $schema . "." . $Tango::Config::tablaproveedores; 
			$query_stmt   .= " WHERE fecha_inha = '1800-01-01 00:00:00.000' "; 
		    $query_stmt   .= " ORDER BY desc_proveedor ASC";
		
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_stmt . '  <br>');  
		    $query->querymultiple($query_stmt);
		        
		    my $filas_proveedores=$query->getfilas();
		    my $cantfilas_provee=$query->getcantfilas();

		 	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('ID PROVEEDOR: ' . $Tango::Config::campo_id_proveedor);
					     	    		 $Std::Config::debugging_digikol->ShowOnDebug('Fila proveedor: ' . 
														$filas_proveedores->[$indice_provee]{"'" . $Tango::Config::campo_id_proveedor. "'"} );
														
					 if ($filas_proveedores->[$indice_provee]{'ID_CPA01'} eq $proveedor_selected)
        			 	{$txt_comboproveedores.="<option value=\"" . 
									$filas_proveedores->[$indice_provee]{'ID_CPA01'} . "\" selected>" . 
									$filas_proveedores->[$indice_provee]{'desc_proveedor'} . "</option>\n";}
        			 else
	        			{$txt_comboproveedores.="<option value=\"" . 
									$filas_proveedores->[$indice_provee]{'ID_CPA01'} . "\">".
									$filas_proveedores->[$indice_provee]{'desc_articulo'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
									$filas_proveedores->[$indice_provee]{'desc_proveedor'} . "\",\"" . 
									$filas_proveedores->[$indice_provee]{'ID_CPA01'} . "\")\n";
		    }
    }

	$txt_combosucursales.="</SELECT>\n";
	$txt_comboproveedores.="</SELECT>\n";

	$txt_java.="var temp=document.precios.proveedor\n";
	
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

	return ($txt_combosucursales, $txt_comboproveedores,  $txt_java);
}

sub ArmoTablaPuertos () {
	my $id_sucursal		= shift;
	my $proveedor		= shift;
	my $obj_articulo	= shift;
	my $txt_errores		= shift;

	my $arreglopuertos;
	my $cantpuertos = 0;

	if ($obj_articulo->dependeDelPuerto())
		{
			#=== Cargo el Array de Puertos
			my $querypuertos= Std::Query->new($conexionbd->conexion());
			$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");
			$arreglopuertos	= $querypuertos->getfilas();
			$cantpuertos   	= $querypuertos->getcantfilas();
		}
	elsif ($obj_articulo->dependeDeLaOperacion())
		{
			$cantpuertos =1;
			$arreglopuertos->[0]{'id_puerto'} = "GEN";
			$arreglopuertos->[0]{'descripcion'} = "No aplica";
		}
	else
		{
			$cantpuertos =1;
			$arreglopuertos->[0]{'id_puerto'} = "GEN";
			$arreglopuertos->[0]{'descripcion'} = "Cualquier Puerto";
		}

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=0>\n";
	
	if ($obj_articulo->precioPorSistema())
	{
		#==== Header de la Columna Selección
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_seleccion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Seleccionar');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}

	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_uni');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Precio Unitario');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Default
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_default');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Default');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {

	 	my $id_puerto			=$arreglopuertos->[$x_puertos]{'id_puerto'};
	 	my $desc_puerto			=$arreglopuertos->[$x_puertos]{'descripcion'};

	 	my $precio		= $forminput->getfield('precio_' . $id_puerto);
	 	my $bonificacion= $forminput->getfield('bonificacion_' . $id_puerto);
	 	my $default		= $forminput->getfield('default_' . $id_puerto);

		#===========================================
		# Traigo Prestador del Item
		#===========================================
		my $prestador	= Ope::Prestador->new($conexionbd->conexion());
		my $datos_prestador	= $prestador->getPrestador($id_puerto,$obj_articulo->getProperty('id_item'), $id_sucursal, $proveedor);

		$precio 		= $datos_prestador->{'precio_unitario'};
		$bonificacion	= $datos_prestador->{'bonificacion_isa'};
		$default 		= $datos_prestador->{'prestador_default'};
		

        $listado_html .= "<tr>\n";
		
		if ($obj_articulo->precioPorSistema())
		{	   
				#==== Checkbox para imprimir	
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','checkbox');
				$tag->setproperty('name','checkpuerto');
				$tag->setproperty('value',$x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				if ( $datos_prestador->{'id_puerto'} )
				{
					$tag->setproperty('checked',1);
				} else {
					$tag->setproperty('checked',0);
				}	
				my $atributos=undef;
				$atributos->{'maxlength'}='10';
				
				 
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "<td>\n" ; 
				$listado_html .=$tag->gethtml();
				$listado_html .= "</td>\n" ; 
        }               

		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$desc_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna precio
		my $content;
		if ($obj_articulo->precioPorSistema())
			{
			
				my $campoaux = Std::HTMLObject->new();
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','precio_' . $id_puerto);
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','decimal');
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$content=$campoaux->gethtml() . "x Sistema";
			}
		else
			{
				my $precio_aux=$precio;
				if ($precio_aux ne "")
					{
						my $numero = Std::Numero->new($precio);
						$precio_aux=$numero->FormatoNumero('DECIMAL')
					}

				my $campoaux = Std::HTMLObject->new();
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','precio_' . $id_puerto);
				$campoaux->setproperty('value',$precio_aux);
				my $atributos=undef;
				$atributos->{'size'}='5';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','decimal');
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$content="\$ " . $campoaux->gethtml();
			}

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio_unitario' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Default
		my $v_combo_default	= &ArmoComboDefault('default_' . $id_puerto ,$default);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','datos_default_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$v_combo_default->gethtml('N'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   $listado_html .= "<tr>\n";

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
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
	elsif ($nextaction eq "articulos")
		{
			 if (!($proveedor_input))
			 	{
				 $txt_errores .= "Debe Seleccionar un Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}
		}
	elsif ($nextaction eq "edit")
		{
			 if (!($proveedor_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}

			 if (!($articulo_input))
			 	{
				 $txt_errores .= "Debe Seleccionar un Artículo.<br>\n";
				 $nextaction = 'articulos';
			 	}
		}
	elsif ($nextaction eq "update")
		{
			  if (!($id_sucursal_input))
			 	{
				 $txt_errores .= "Debe Seleccionar la Sucursal.<br>\n";
				 $nextaction = 'select';
			 	}
				
			 if (!($proveedor_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}

			 if (!($articulo_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Artículo.<br>\n";
				 $nextaction = 'articulo';
			 	}

			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(),$id_sucursal_input, $articulo_input);

			my $hay_puertos = 0;

			#=== Cargo el Array de Puertos
			my $querypuertos= Std::Query->new($conexiondb);
			$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");
			my $arreglopuertos	= $querypuertos->getfilas();
			my $cantpuertos   	= $querypuertos->getcantfilas();

		    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			 {
			 	my $id_puerto	=$arreglopuertos->[$x_puertos]{'id_puerto'};
			 	my $desc_puerto	=$arreglopuertos->[$x_puertos]{'descripcion'};
			 	my $precio		= $forminput->getfield('precio_' . $id_puerto);
			 	my $bonificacion		= $forminput->getfield('bonificacion_' . $id_puerto);
			 	my $default		= $forminput->getfield('default_' . $id_puerto);

				if ($precio) 
					{
					 ### Cargo algo para el Puerto
					 $hay_puertos = 1;

					 if ((!$precio) && (!$obj_articulo->precioPorSistema()))

					 	{
						 $txt_errores .= 'Debe ingresar el precio unitario para ' . $desc_puerto . "<br>\n";
						 $nextaction = 'edit';
					 	}

					 if (($precio<0) && (!$obj_articulo->precioPorSistema()))
					 	{
						 $txt_errores .= 'El precio no debe ser negativo  ' . $desc_puerto . "<br>\n";
						 $nextaction = 'edit';
					 	}

					}
			 }

	 	 #if (!($hay_puertos))
		 #	{
		 #	 $txt_errores .= "Debe cargar precios para al menos un puerto.<br>\n";
		 #	 $nextaction = 'edit';
		 #	}
		}

   return $nextaction, $txt_errores;
}

sub PreparoTablaArticulos() {

	my $id_sucursal		= shift;
	my $id_proveedor	= shift;
	

	#=== Cargo el Array de Items

	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_items.id_item				 	as id_item, ";
	$queryst.=" isa_items.descripcion			 	as desc_item, ";
	$queryst.=" isa_items.forma_calculo			 	as forma_calculo, ";
	$queryst.=" isa_prestaciones.id_puerto			as id_puerto, ";
	$queryst.=" isa_puertos.descripcion				as desc_puerto, ";
	$queryst.=" isa_prestaciones.precio_unitario	as precio, ";
	$queryst.=" isa_prestaciones.bonificacion_isa	as bonificacion_isa, ";
	$queryst.=" isa_prestaciones.prestador_default	as prestador_default ";
	$queryst.="FROM isa_items, isa_rubros_items, isa_sub_rubros_items, isa_prestaciones ";
	$queryst.="LEFT OUTER JOIN isa_puertos ON isa_puertos.id_puerto		= isa_prestaciones.id_puerto ";
	$queryst.="WHERE isa_items.id_sub_rubro 	= isa_sub_rubros_items.id_sub_rubro ";
	$queryst.="  AND isa_rubros_items.id_rubro 	= isa_sub_rubros_items.id_rubro ";
	$queryst.="  AND isa_items.id_item			= isa_prestaciones.id_item";
	$queryst.="  AND isa_items.id_sucursal		= isa_prestaciones.id_sucursal";
	$queryst.="  AND isa_prestaciones.id_proveedor		= " . $id_proveedor . " ";
	$queryst.="  AND isa_prestaciones.id_sucursal		= " . $id_sucursal . " ";
	$queryst.="  AND isa_items.id_estado		= 'OK' ";
	$queryst.="  ORDER BY orden_impresion, desc_item, desc_puerto ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Ope_precios.cgi : PreparoTablaArticulos  : ' . $queryst . '<br>');



	my $queryitems		= Std::Query->new($conexionbd->conexion());
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $obj_prestador = Ope::Prestador->new($conexionbd->conexion());

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    my $rubroant="";
    my $subrubroant="";
    my $itemant="";

	#==== Header de la Columna Rubro
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_rubro');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Rubro');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna SubRubro
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_subrubro');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','SubRubro');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Articulo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Precio');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	# #==== Header de la Columna Bonificacion
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_bonificacion');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Bonificación a ISA');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Default
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_default');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Def');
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

    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
        $listado_html .= "<tr>\n";

		my $content_rubro		="";
		my $content_sub_rubro	="";
		my $content_item	 	="";
		my $botonera_item	 	="";

		# if ($arregloitems->[$x_items]{'id_rubro'} ne $rubroant)
			# {
				# $rubroant = $arregloitems->[$x_items]{'id_rubro'};
				# $content_rubro  = $arregloitems->[$x_items]{'desc_rubro'};
			# }

		# if ($arregloitems->[$x_items]{'id_sub_rubro'} ne $subrubroant)
			# {
				# $subrubroant = $arregloitems->[$x_items]{'id_sub_rubro'};
				# $content_sub_rubro  = $arregloitems->[$x_items]{'desc_sub_rubro'};
			# }

		if ($arregloitems->[$x_items]{'id_item'} ne $itemant)
			{
				$itemant = $arregloitems->[$x_items]{'id_item'};
				$content_item  = $arregloitems->[$x_items]{'desc_item'};
				$botonera_item = $obj_prestador->getBotonera($id_sucursal, $id_proveedor,$arregloitems->[$x_items]{'id_item'},$arregloitems->[$x_items]{'desc_item'})
			}

		# #==== Detalle de la Columna Rubro
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','rubro_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$content_rubro);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna SubRubro
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','subrubro_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$content_sub_rubro);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Detalle de la Columna item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','item_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content_item);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Puerto
		my $content = $arregloitems->[$x_items]{'desc_puerto'};
		if ($content eq "")
			{
				if ($arregloitems->[$x_items]{'id_puerto'} eq "GEN")
					{$content = "No Aplica";}
				else
					{$content = "Puerto desconocido: ".$arregloitems->[$x_items]{'id_puerto'};}
			}
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Precio
		my $content="";
		if ($arregloitems->[$x_items]{'forma_calculo'} eq "SI")
			{$content="x Sistema";}
		else
			{
				my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio'});
				$content=$numero->FormatoNumero('MONEDA');
			}
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Bonificacion
		# my $content="";
		# my $numero = Std::Numero->new($arregloitems->[$x_items]{'bonificacion_isa'} / 100);
		# $content=$numero->FormatoNumero('PORCENTAJE');
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','bonificacion' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Default
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','default_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arregloitems->[$x_items]{'prestador_default'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$botonera_item);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }


   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Proveedor sin ítems
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Este Proveedor aún no tiene prestaciones cargadas.');
		my $atributos=undef;
		$atributos->{'colspan'}='8';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}

   $listado_html .= "</table>\n";

   return $listado_html;
}

sub ArmoComboArticulos {
	my $id_sucursal		= shift;
	my $id_proveedor 	= shift;

	#===========================================
	# Traigo Artículos
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  isa_items.id_item				 	as id_item, ";
	$queryst.="  isa_items.descripcion			 	as desc_item ";
	$queryst.=" FROM isa_items ";
	$queryst.=" WHERE isa_items.id_estado		= 'OK' ";
	$queryst.="   AND isa_items.id_sucursal		= " . $id_sucursal;
	$queryst.="   AND NOT EXISTS (SELECT * FROM isa_prestaciones ";
	$queryst.="   					WHERE isa_prestaciones.id_proveedor = " . $id_proveedor . " ";
	$queryst.="   					  AND isa_prestaciones.id_item = isa_items.id_item ";
	$queryst.="   					  AND isa_prestaciones.id_sucursal = " . $id_sucursal . "	) ";
	$queryst.="  ORDER BY desc_item ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Traigo artículos  : ' . $queryst . '<br>');

	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);
	my $arregloarticulos	= $queryarticulos->getfilas();
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('articulo');

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_item'},$arregloarticulos->[$x_articulos]{'desc_item'});
	 }

	return $combotipo;
}

sub ArmoComboDefault {
	my $id_name		 = shift;
	my $es_default	 = shift;

	if ($es_default eq "")
		{$es_default = "N"}

	my $combotipo= Std::ComboOpciones->new($id_name, $es_default);
	$combotipo->addopcion('N','No');
	$combotipo->addopcion('S','Si');

	return $combotipo;
}

1;