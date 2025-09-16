#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - MOVIMIENTOS BANCARIOS
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);
##comentario de prueba
use CGI;
use POSIX;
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
use Cmp::Config;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado; 
use Ope::Buque;
use Ope::Cliente;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Crw::Config;
use Crw::CrwOps;

my $param 					= Std::Parametros->new();
my $action					= $param->getparam("action");
my $action2					= $param->getparam("action2");
my $ops 					= $param->getparam("id_operacion");
my $id_operacion 			= $param->getparam("id_operacion");
my $id_cliente 	 			= $param->getparam("id_cliente");
##Estas acciones, son las que tienen archivo adjunto, que rompe al objeto form, entonces tengo que meter este pedazo de código para poder subir el archivo adjunto y tambien para asignar variables que luego voy a usar en lugar del $forminput
if (!($action))
	{$action = "listar";}

my $query			= "";


my $conexionbd = Std::BD->conecto();
 
my $forminput	= Std::Forms->new();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="crwexpenses";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);


my $crwops = Crw::CrwOps->new($conexionbd->conexion());  




	

#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------
##my $fid_empresa			= $query->param("id_empresa");

my $txt_errores = "";
##($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);
&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------


sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	
	
	if ($action eq "listar")
	{	
	
		(my $arreglo, my $cant) = infoMovCab($forminput);
		
		my $grilla = &listCrwMov($arreglo, $cant, $forminput->getfield('id_sucursal'));
		
		
		
		my $tempform = Std::Template->new();

		$tempform->setruta($Crw::Config::formexpenses);
		$tempform->setheaderhtml(0);

		my $camposform;
		my $validaciones="";

		my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
	
			
		$camposform->{'txt_errores'}	= $txt_errores;
		
				#==== Campo sucursal
		($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalesClientes(
																						7 ,$forminput->getfield('cliente'),
																						'id_sucursal', 'cliente', 'constarifavta', $usuario->getProperty('id_usuario') 
																						, '', 'buscador', 'A','');
																						
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Search');
		$camposform->{'boton'} 	= $campoaux->gethtml();
		
		my $v_combo_estado_tarifa	= $crwops->comboEstadoFiles($forminput->getfield('status'));
		$camposform->{'id_estado'}	= $v_combo_estado_tarifa->gethtml('Y');
		
		my $v_combo_estado_tarifa	= $crwops->comboValorised($forminput->getfield('valorised'));
		$camposform->{'valorised'}	= $v_combo_estado_tarifa->gethtml('Y');
			
		$camposform->{'action_form'}	= $Ope::Config::cgiabmtarifVta . "?action=listar";

		$camposform->{'grilla'}	= $grilla;
		
		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
		
	

	}elsif ($action eq "cotizar")
	{
	
	    # -- --------------------------------------
        # -- Nueva temporada
        # -- --------------------------------------
	
		my $tempform = Std::Template->new();
		
		$tempform->setruta($Crw::Config::formcotizar);
		$tempform->setheaderhtml(0);
	
		my $camposform;
		my $validaciones="";
		
		my $errores;
		
		my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $id_operacion);
	
		my $fecha_salida = $operacionaux->getFechaPartida();
		
		if (!$fecha_salida){
			$errores = "The operation does not have a sailing date.";
			$camposform->{'cotiz'} 			= '';
			$camposform->{'action_form'} 	= '';
			$camposform->{'boton'} 			= '';
			$camposform->{'volver'} .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Back\" class=\"botonform\">";

		}else{
			my $season = $crwops->getTarifario($fecha_salida,$id_cliente);
			
			if (!$season){
				$errores = "There is not a valid Rate for this client and operation sailing date (".$fecha_salida.").";
				$camposform->{'cotiz'} 			= '';
				$camposform->{'action_form'} 	= '';
				$camposform->{'boton'} 			= '';
				$camposform->{'volver'} .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Back\" class=\"botonform\">";

			}else{
				
				#==== Campo cotizacion
				$camposform->{'cotiz'} 	= '<td class="celdatextoresaltado">Rate of exchange:</td>
				<td colspan="4" class="celdatextoresaltado">';
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','cotiz');
				$campoaux->setproperty('value',$forminput->getfield('cotiz'));
				my $atributos=undef;
				$atributos->{'size'}='12';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','decimal');
				$campoaux->setproperty('nulos','N');
				$camposform->{'cotiz'} 	.= $campoaux->gethtml();
				$camposform->{'cotiz'} 	.= '</td>';
				
				$camposform->{'volver'} = "";
				
				
				$validaciones.= $campoaux->getvalidacionsubmit();
				
		
		
				
				#==== Botón
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Valorise operation');
				$camposform->{'boton'} 	= $campoaux->gethtml();
				
				$camposform->{'action_form'}	= $Crw::Config::crw_valorisation . '?action=view&action2=valorizar&id_operacion='.$id_operacion.'&id_cliente='.$id_cliente.'&id_categoria=7';
				
			}
		
		}
		

		
			
		
	
		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
		
		$camposform->{'txt_errores'}	= $errores;
	
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
	
		
	}
	else 
		{$pantalla = "Acción Inválida";}
		 
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario); 
	$mensaje->settitulo('Crew Expenses - Results');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


sub infoMovCab()
{
    my $forminput   = shift;
     
    my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal'));
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
			
	$queryst.="select id_operacion, nro_ext_operacion, id_cliente, nombre_buque, cerrado, valorizado,  [1] as immi_off,[2] as immi_on,[3] as visa_on,[4] as trf_on,[5] as trf_off,[6] as hotel_on,[7] as hotel_off
	from (
	SELECT id_crw_mov, m.id_operacion, m.id_cliente, m.id_categoria, b.nombre as nombre_buque, m.cerrado, valorizado, o.nro_ext_operacion
				FROM nav_crw_mov_cab m
				join isa_operaciones_cab o on m.id_operacion = o.id_operacion
				join isa_buques b on b.id_buque = o.id_buque
				join nav_crw_categories c on m.id_categoria = c.id_categoria 
				where c.ext_archivo = 'xlsx' ";
	
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND o.id_operacion = " . $forminput->getfield('id_operacion');}
	
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND o.nro_ext_operacion like '%" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND o.id_buque = " . $forminput->getfield('buque');}
	
	if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne  '0')
		{$queryst.="  AND o.id_cliente = " . $forminput->getfield('cliente');}
	
	if ($forminput->getfield('status') ne "")
		{$queryst.="  AND m.cerrado = " . $forminput->getfield('status');}
	
	if ($forminput->getfield('valorised') ne "")
		{$queryst.="  AND m.valorizado = " . $forminput->getfield('valorised');}
		
	$queryst.="	) as data
				PIVOT
	( count(id_crw_mov) 
		FOR id_categoria in ([1],[2],[3],[4],[5],[6],[7] )
	) AS pvt
	";
	
	$queryst.=" ORDER BY substring(nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";

			
	## Se agrega este substring para que liste las operaciones por año y numero...sino las va intercalando.
    			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado mov crw: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant		= $query->getcantfilas();
	
	
	return ($arreglo, $cant);  
}

sub listCrwMov(){
    
    my $arreglo 	= shift;
    my $cant    	= shift;
	my $id_sucursal	= shift;
    
    my $listado_html	="";

	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
    #==== Header de la Columna Id
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Operation');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Client');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Vessel');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Port');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Fecha Salida
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Departure');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Immigration on');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Immigration off');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Visa on');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Transportation on');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Transportation off');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Hotel on');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cat
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cat');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Hotel off');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna status
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_s');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Status');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna status
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_s');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Valorised');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Actions');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	$listado_html .= "</tr>\n";
						
	for (my $x=0; $x<$cant; $x++)
			 {
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->setProperty('id_operacion',$arreglo->[$x]{'id_operacion'});
				$operacionaux->setProperty('id_estado_actual',$arreglo->[$x]{'estado'});
				my $buqueaux 	 = Ope::Buque->new($conexionbd->conexion(), $operacionaux->getProperty('id_buque'));
				my $clienteaux 	 = Ope::Cliente->new($conexionbd->conexion(), 
												'7',
												$arreglo->[$x]{'id_cliente'});
				
			    $listado_html .= "<tr>\n";

				#==== Detalle de la Columna Nro externo de la operacion
				my $content	= $arreglo->[$x]{'nro_ext_operacion'};
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$clienteaux->getProperty('descripcion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $v_buque = $arreglo->[$x]{'nombre_buque'} ;
				my $buqueaux	= Ope::Buque->new($conexionbd->conexion());
				$buqueaux->getDatosBuqueCotizacion($arreglo->[$x]{'id_operacion'});
				$v_buque = $buqueaux->getProperty('nombre');
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$v_buque);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $puertos 	 = $crwops->getPuertosOpe($arreglo->[$x]{'id_operacion'});

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','port_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$puertos);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				(my $fecha_entrada, my $fecha_salida) = $crwops->getFechasInOut($arreglo->[$x]{'id_operacion'});

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','departure_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$fecha_salida);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'immi_on'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'immi_off'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'visa_on'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}				
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'trf_on'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}				
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'trf_off'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $carga = "";
				if ($arreglo->[$x]{'hotel_on'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $carga = "";
				if ($arreglo->[$x]{'hotel_off'}){
					$carga = 'UPD';
				}else{
					$carga = '-';
				}
				
				#==== Detalle de la Columna cat
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cat' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$carga);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
	
				my $status = "";
				if ($arreglo->[$x]{'cerrado'}){
					$status = 'Closed';
				}else{
					$status = 'Open';
				}
				
				#==== Detalle de la Columna status
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','status' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$status);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
				
				my $valorised = "";
				if ($arreglo->[$x]{'valorizado'}){
					$valorised = 'Yes';
				}else{
					$valorised = 'No';
				}
				
				#==== Detalle de la Columna status
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','status' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$valorised);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
				
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$crwops->getBotoneraExp($arreglo->[$x]{'id_operacion'}, $arreglo->[$x]{'id_cliente'},$arreglo->[$x]{'cerrado'}, $arreglo->[$x]{'valorizado'}));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	
 
			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cant == 0)
				{$listado_html = "Your search returned no results.";}
			
	return $listado_html;
		
}
##my $crw_off = Crw::CrwOff->new($conexionbd->conexion());
##

	    
	   
	   
	   
 
 



1;