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
use Ope::Articulo;
use Std::HTMLObject;
use Ope::PlanCuenta;

my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abm-plancuentas";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $grupo_usuario = $usuario->getGrupoUsuario(); 
my $param 					= Std::Parametros->new();
my $id_plan_input			= $param->getparam("id_plan");
my $id_cliente_input		= $param->getparam("id_cliente");
my $id_categoria_input		= $param->getparam("id_categoria");
my $id_sucursal_input		=  $param->getparam("id_sucursal");
my $action					= $param->getparam("action");

if (!($action))
	{$action = "consulta";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";
my $tipo_input	= "";

my $id_sucursal;
			
if ($id_sucursal_input){
	$id_sucursal = $id_sucursal_input;
}else{
	$id_sucursal = $forminput->getfield('id_sucursal');
}



($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);

exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;

	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ( $action eq "select")
	{
	
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $planCuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			$camposform->{'botonera'}= $planCuentaaux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}
	elsif($action eq "alta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formplacuentas);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $planCuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());	
			
			
			
			#==== Campo sucursal
			##agrego el mostrar_regla para que muestre en lugar del cod_cliente la regla comercial LFS
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
			($camposform->{'id_sucursal'},$camposform->{'id_cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						$id_sucursal ,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'id_cliente', 'abm_plancuentas', $usuario->getProperty('id_usuario') 
																						, '', 'buscador', 'A');																
					
			
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', '');
			$camposform->{'id_estado'}= $v_id_estado->gethtml('N');	
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $planCuentaaux->getBotonera($permisos, 'INICIAL');
		
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
		

			$camposform->{'action_form'}	= $Ope::Config::cgiplandecuentas . "?action=guardar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "guardar")
		{
			#Grabo la cotización por Default
			my $planCuentaaux	= Ope::PlanCuenta->new($conexionbd->conexion());
			$Std::Config::debugging_digikol->ShowOnDebug('ID de cliente a agregar : x' .  $forminput->getfield('id_cliente') . 'x  <br>'); 
			
			$planCuentaaux->setProperty('id_sucursal', $forminput->getfield('id_sucursal'));
			$planCuentaaux->setProperty('id_cliente', $forminput->getfield('id_cliente'));
			
			my $errores="";
			
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			$query_tran->inittran(); 	
			my $pc_aux	= Ope::PlanCuenta->new($conexionbd->conexion()
			                                    , $forminput->getfield('id_sucursal')
			                                    , $forminput->getfield('id_cliente')
												);
			if ($pc_aux->getProperty('id_cliente') ne "") {
				$errores = "Existe plan de cuentas para el cliente seleccionado.<br>";
			} else { 
				$errores.=$planCuentaaux->graboPlanCuenta();
			}

			$Std::Config::debugging_digikol->ShowOnDebug('Insert plan de cuentas : x' . $errores . 'x  <br>'); 			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación del plan de cuentas:<br><br>" . $errores . "<br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{
					$query_tran->committran();
					$pantalla = "El plan de cuentas se ha generado con éxito.<br><br>Para visualizarlo <a href=\"" . $Ope::Config::cgiplandecuentas .
																"?action=view&id_sucursal=" . $planCuentaaux->getProperty('id_sucursal') . 
																"&id_cliente=" . $planCuentaaux->getProperty('id_cliente') . "\">Click Aquí</a>";
							
				}
	}
	elsif($action eq "consulta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formplacuentas);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $planCuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());	
			#==== Campo Puerto
			#==== Campo sucursal
			##agrego el mostrar_regla para que muestre en lugar del cod_cliente la regla comercial LFS
			# my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion());
			# ($camposform->{'id_sucursal'},$camposform->{'id_plancuenta'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						# $camposform->{'id_sucursal'} ,$forminput->getfield('id_cliente'),
																						# 'id_sucursal', 'id_cliente', 'abm_plancuentas', $usuario->getProperty('id_usuario') 
																						# , '', 'buscador', 'A');	
			my $v_comboPlanCuentas					= Std::ComboTabla->new($conexionbd->conexion(),'id_plancuentas', 'nav_planCuentas' , 'id_planCuentas', 'nombre_plan', $forminput->getfield('id_planCuentas'),'','');
			$camposform->{'id_plancuentas'}			= $v_comboPlanCuentas->gethtml('Y');	
			
			#==== Campo id_estado
			my $v_id_estado							= &ArmoComboEstado('id_estado', '');
			$camposform->{'id_estado'}				= $v_id_estado->gethtml('Y');							
        
			(my $cant_planes, my $arreglo_planes) 	= $planCuentaaux->getPlanCuentas($forminput->getfield('id_plancuentas'), $forminput->getfield('id_estado'));
			my $resultado 							= &listoPlanCuentas($cant_planes, $arreglo_planes);
			
			$camposform->{'tabla_planes'} = $resultado;
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $planCuentaaux->getBotonera( 'INICIAL');
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiplandecuentas . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "listar")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $plandeCuentasAux = Ope::PlanCuenta->new($conexionbd->conexion());
			my $cant_items 		= 0;
			my $arreglo_items;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			($cant_items, $arreglo_items) = $plandeCuentasAux->getPlanCuentas($forminput->getfield('id_plancuentas'), $forminput->getfield('id_estado'));
			
							
			if ( $cant_items eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No hay plan de cuentas para la selección realizada <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
			
				$Std::Config::debugging_digikol->ShowOnDebug('Antes de ir al listado:'	. $cant_items	. '... <br>');
				
				
				$pantalla = &listoPlanCuentas($cant_items, $arreglo_items);
			}
			
			
			# my $resultado =&listoOperacionesMovimientos($q);	
			# if ( $q->param('salida') eq 'EX') {
			
				# $pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
			# } else	{
				# $pantalla=$resultado;
			# }
			 
			$camposform->{'botonera'}= '';
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
						
	}
	elsif ($action eq "view")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $plandeCuentasAux = Ope::PlanCuenta->new($conexionbd->conexion(), $id_plan_input);
			
			my $cant_items 		= 0;
			my $arreglo_items;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			($cant_items, $arreglo_items) = $plandeCuentasAux->getDetallePlanCuentas();
			
			if ( $cant_items eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No hay items para el departamento seleccionado <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
				$pantalla = &listoArticulosxPlanCuenta($cant_items, $arreglo_items);
			}
			 
			$camposform->{'botonera'}= '';
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
						
		}			
	
	else
		{my $pantalla = "Acción Inválida";}

	#===== ARMO PANTALLA
	
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	
	   if ($tipo_input eq "popup")
		{$mensaje->settemplate($Std::Config::templatehelppopup);}
		
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Plan de Cuentas');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();
	
	return 1;
}

sub ArmoComboEstado {

	my $id_name			= shift;
	my $id_estado		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_estado);
	$combotipo->addopcion('1','Activo');
	$combotipo->addopcion('0','Inactivo');
}	

sub armoComboSucursalesItems {

	my $sucursal_selected	= shift;
	my $item_selected		= shift;
	my $id_usuario			= shift;
	my $on_change			= shift;
	#===== SUCURSALES

    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('QUERY SUCURSALES: ' . $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_java="";
	my $txt_comboitems="";

	##===== Inicializo Combos
	$txt_combosucursales.="<SELECT id = \"id_sucursal\" name=\"id_sucursal\" onChange=\"redirect(this.options.selectedIndex)".$on_change."\" >\n";
	$txt_comboitems		.="<SELECT name=\"id_item\" id=\"id_item\" >\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document.abm_item.id_sucursal.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$item_selected)
		   			 	{$txt_comboitems.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboitems.="<option value=\"0\"> </option>\n";}
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">
										" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new($conexionbd->conexion());
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT ID_STA11 as id_item , * , DESCRIPCIO + ' (' + COD_ARTICU COLLATE Modern_Spanish_CI_AI + ')' as desc_articulo"; 
		    $query_stmt   .= " FROM " . $base . "." . $schema . "." . $Tango::Config::tablaarticulos; 
			 $query_stmt   .= " WHERE  perfil != 'N' "; 
		    $query_stmt   .= " ORDER BY DESCRIPCIO ASC";
		
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . $query_stmt . '  <br>');  
		    $query->querymultiple($query_stmt);
		        
		    my $filas_items=$query->getfilas();
		    my $cantfilas_items=$query->getcantfilas();

		 	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_items=0; $indice_items<$cantfilas_items; $indice_items++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('Query Items: ' . $filas_items->[$indice_items]{'id_item'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_items->[$indice_items]{'id_item'} eq $item_selected)
        			 	{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\" selected>" . $filas_items->[$indice_items]{'desc_articulo'} . "</option>\n";}
        			 else
	        			{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\">". $filas_items->[$indice_items]{'desc_articulo'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_items+1]=new Option(\"" . 
									$filas_items->[$indice_items]{'desc_articulo'} . "\",\"" . $filas_items->[$indice_items]{'id_item'} . "\")\n";
		    }
    }

	$txt_combosucursales.="</SELECT>\n";
	$txt_comboitems.="</SELECT>\n";

	$txt_java.="var temp=document.abm_item.id_item\n";
	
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

	return ($txt_combosucursales, $txt_comboitems,  $txt_java);
}

sub listoPlanCuentas {

	my $cant_items		= shift;
	my $arreglo_items	= shift;
	
  
    my $listado_html	="";		
	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	
    #==== Header de la Columna Plan de Cuentas
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_plancuentas');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Plan de Cuentas');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	
    #==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html .= "</tr>\n";
	
	for (my $x_plan=0; $x_plan<$cant_items; $x_plan++)
	{
	
	
		$Std::Config::debugging_digikol->ShowOnDebug('Cuenta en listado :'	. $arreglo_items->[$x_plan]{'id_planCuentas'}	. '... <br>');
	
		my $plancuentaaux	= Ope::PlanCuenta->new($conexionbd->conexion(),$arreglo_items->[$x_plan]{'id_planCuentas'} );
			
		
	$Std::Config::debugging_digikol->ShowOnDebug('Cuenta en listado - OBJ :'	. $plancuentaaux->getProperty('id_planCuentas'));	
		
		#==== Detalle de la Columna Plan de cuentas
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_plan'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$plancuentaaux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			 	

		$listado_html .= "</tr>\n";
	 }
	$listado_html .= "</table>\n";

	if ($cant_items == 0)
	{$listado_html = "No hay Planes.";}
			
	return $listado_html;
}



sub listoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
    #==== Header de la Columna Id
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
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

	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $id_sucursal eq '7')
	{
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Zarpada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_zarpada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha de Zarpada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}

	#==== Header de la Columna Estado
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

	$listado_html .= "</tr>\n";
						
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
			 {
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->setProperty('id_operacion',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				$operacionaux->setProperty('id_estado_actual',$arreglooperaciones->[$x_operaciones]{'estado'});
				
			    $listado_html .= "<tr>\n";
				if ($id_sucursal ne '7')
				{
					#==== Detalle de la Columna Id
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','id_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}
				
				#==== Detalle de la Columna Nro externo de la operacion
				my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
				if (!$content)
					{$content	= "Sin asignar";}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','id_sucursal_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				
				$listado_html.=$tag->gethtml();
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				## Si el buque es TBN debo buscar su nombre  en la tabla relacionada con la operacion
				my $v_buque = $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ;
				if ( !$v_buque )
				{
					my $buqueaux	= Ope::Buque->new($conexionbd->conexion());
					$buqueaux->getDatosBuqueCotizacion($arreglooperaciones->[$x_operaciones]{'id_operacion'});
					$v_buque = $buqueaux->getProperty('nombre');
					
				}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$v_buque);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				if ( $id_sucursal eq '7')
				{
					
					#==== Detalle de la Columna Puerto
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','puerto_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'descripcion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Zarpada
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','zarpada_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'fecha_salida_real'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}

				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);

				my $fecha_estado = Std::Fecha->new($arreglooperaciones->[$x_operaciones]{'fecha'});
				$tag->setproperty('content', $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'}) . " (" . $arreglooperaciones->[$x_operaciones]{'fecha'} . ")");
				
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$operacionaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	

			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantoperaciones == 0)
				{$listado_html = "No hay Operaciones.";}
			
	return $listado_html;
		
}

sub listoArticulosxPlanCuenta{

	my $cant_items		= shift;
	my $arreglo_items	= shift;
	
	my $listado_html	="";		
	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	
    #==== Header de la Columna Plan de Cuentas
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_plancuentas');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Plan de Cuentas');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Depto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_depto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Depto Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna NombreItem Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nombre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nombre Item Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna NombreItem Navijet
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_itemmadre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nombre Item Navijet');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna NombreItem Navijet
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_orden');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Orden Impresion Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
   	
	$listado_html .= "</tr>\n";
	
	for (my $x_plan=0; $x_plan<$cant_items; $x_plan++)
	{
	
		#==== Detalle de la Columna Plan de cuentas
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_plan'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna depto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_depto_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_depto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna sucursal
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_depto_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_sucursal'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna item Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemCli_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_item'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna item navi
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemCli_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'nombre_item_navi'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna orden de impresion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','orden_impr_' . $x_plan);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglo_items->[$x_plan]{'order_list'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
			 	

		$listado_html .= "</tr>\n";
	 }
	$listado_html .= "</table>\n";

	if ($cant_items == 0)
	{$listado_html = "No hay Articulos para este plan de cuentas.";}
			
	return $listado_html;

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
	

   return $nextaction, $txt_errores;
}


sub ArmoComboFormula {

	my $id_name			= shift;
	my $id_formula		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_formula);
	$combotipo->addopcion('SI','Programa');
	$combotipo->addopcion('FO','Formula');
	$combotipo->addopcion('ST','Estándar');
	
	return $combotipo;
}

sub ArmoComboCalculo {

	my $id_name			= shift;
	my $id_calculo		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_calculo);
	$combotipo->addopcion('S','Si');
	$combotipo->addopcion('N','No');
	
	
	return $combotipo;
}


sub ArmoComboBonificable {

	my $id_name			= shift;
	my $id_estado		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_estado);
	$combotipo->addopcion('0','NO');
	$combotipo->addopcion('1','SI');

	
	return $combotipo;
}
sub ArmoComboFacturacion {

	my $id_name			= shift;
	my $id_facturacion		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_facturacion);
	$combotipo->addopcion('OCR','Genera OC');
	$combotipo->addopcion('OCM','Genera OC Permite modificar Precio');
	$combotipo->addopcion('NOC','No genera OC');
	
	return $combotipo;
}

1;