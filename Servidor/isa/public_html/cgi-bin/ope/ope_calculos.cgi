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
use Ope::Buque;
use Ope::Puerto;
use Ope::Operacion;
use Ope::Calculos;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="calculos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $tipo_input			= $param->getparam("tipo");
my $articulo_input		= $param->getparam("articulo");
my $buque_input			= $param->getparam("buque");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "select";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
if ($forminput->getfield('buque'))
	{$buque_input = $forminput->getfield('buque');}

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

			$tempform->setruta($Ope::Config::formcalculos);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
		

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Continuar');
			$pantalla.= $campoaux->gethtml();

			#==== Campo Buque
			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');			
			$camposform->{'buque'}	= $v_combo_buques->gethtml('N');

			#==== Campo Articulo
			my $v_combo_articulos	= &ArmoComboArticulos();
			$camposform->{'articulo'}= $v_combo_articulos->gethtml('N','', 'value', 'asc');

			$camposform->{'parametros'}= '';
			$camposform->{'tabla'}= '';

			$camposform->{'txt_errores'}	= $txt_errores;

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Seleccionar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi --> select  <br>' );
			

			$camposform->{'action_form'}	= $Ope::Config::cgicalculos . "?action=parametros&tipo=" . $tipo_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "parametros")
		{
			my $tempform = Std::Template->new();
			
			$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi --> parametros  <br>' );

			$tempform->setruta($Ope::Config::formcalculos);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			#==== Campo Articulo
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','articulo');
			$campoaux->setproperty('value',$articulo_input);

			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(),1, $articulo_input);

			$camposform->{'articulo'} = $campoaux->gethtml() . "Articulo: " . $obj_articulo->getProperty('descripcion');


			#==== Campo Buque
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','buque');
			$campoaux->setproperty('value',$buque_input);

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$buque_input);
			$camposform->{'buque'}	= $campoaux->gethtml() . "Buque: " . $obj_buque->getProperty('nombre');
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Calcular');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			my ($parametros, $validaciones) = &PidoParametros($obj_articulo);

			$camposform->{'parametros'} = $parametros;
			
			$camposform->{'tabla'} = "";

			$camposform->{'action_form'}	= $Ope::Config::cgicalculos . "?action=calcular&tipo=" . $tipo_input;
			$camposform->{'txt_errores'}	= $txt_errores;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "calcular")
		{
			my $tempform = Std::Template->new();
			
			$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi --> calcular  <br>' );

			$tempform->setruta($Ope::Config::formcalculos);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			#==== Campo Articulo
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','articulo');
			$campoaux->setproperty('value',$articulo_input);

			my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 1 , $articulo_input);

			$camposform->{'articulo'} = $campoaux->gethtml() . "Articulo: " . $obj_articulo->getProperty('descripcion');


			#==== Campo Buque
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','buque');
			$campoaux->setproperty('value',$buque_input);

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$buque_input);
			$camposform->{'buque'}	= $campoaux->gethtml() . "Buque: " . $obj_buque->getProperty('nombre');
			
			if ($tipo_input eq "popup")
				{$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');}
			else
				{$camposform->{'boton'} 	= &armoboton("Volver", 'BACK');}

			my ($parametros, $validaciones) = &Calcular($obj_articulo);

			$camposform->{'parametros'} = $parametros;
			
			$camposform->{'tabla'} = "";

			$camposform->{'action_form'}	= $Ope::Config::cgicalculos . "?action=calcular&tipo=" . $tipo_input;
			$camposform->{'txt_errores'}	= $txt_errores;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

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
	$mensaje->settitulo('Calculos');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub PidoParametros () {
	my $obj_articulo	= shift;
	my $txt_errores		= shift;

    my $listado_html	="";
    my $validaciones	="";
    
    $listado_html .= "<table align=\"center\" border=0 cellpadding=2 cellspacing=0>\n";

	if (($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'}) ||
	   	($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA'})
	   )
		{
			my $v_puerto_desde	= Std::ComboTabla->new($conexionbd->conexion(),'puerto_desde', "isa_puertos WHERE id_estado = 'OK'" , 'id_puerto', 'descripcion', '','','');
			my $v_puerto_hasta	= Std::ComboTabla->new($conexionbd->conexion(),'puerto_hasta', "isa_puertos WHERE id_estado = 'OK'" , 'id_puerto', 'descripcion', '','','');

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto desde:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_puerto_desde->gethtml('N'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Detalle de la Columna Puerto Hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto hasta:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_puerto_hasta->gethtml('N'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$listado_html .= "</tr><tr>\n";
			
			#==== Header Arrival Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Arrival Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
						
			$listado_html.="<td>\n";			
			#==== Campo Arrival Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$tag->setproperty('atributos',$atributos);
			$tag->setproperty('validacion','decimal');
			$tag->setproperty('nulos','N');
			$listado_html 	.= $tag->gethtml();
			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
            $listado_html .= "</tr><tr>\n";
            
			#==== Campo Sailing Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Sailing Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
			
			$listado_html.="<td>\n";
            #==== Campo Sailing Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html 	.= $tag->gethtml();
			$listado_html.="</td>\n";
		    $listado_html .= "<tr>\n";
		}
	elsif (
	   	($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_PUERTO'}) 
	   )
		{
			my $v_puerto	= Std::ComboTabla->new($conexionbd->conexion(),'puerto', "isa_puertos WHERE id_estado = 'OK' " , 'id_puerto', 'descripcion', '','','');

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_puerto->gethtml('N'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
			
			#==== Header Arrival Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Arrival Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Campo Arrival Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$tag->setproperty('atributos',$atributos);
			$tag->setproperty('validacion','decimal');
			$tag->setproperty('nulos','N');
			$listado_html 	.= $tag->gethtml();
			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";
            
			#==== Campo Sailing Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Sailing Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
				
			$listado_html.="<td>\n";
			
			#==== Campo Sailing Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html 	.= $tag->gethtml();
			$listado_html.="</td>\n";
			$listado_html .= "<tr>\n";

		}
	elsif (
	   	($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'ANCHORAGE'}) 
	   )
		{
			my $v_puerto	= Std::ComboTabla->new($conexionbd->conexion(),'puerto', "isa_puertos WHERE id_estado = 'OK' " , 'id_puerto', 'descripcion', '','','');

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_puerto->gethtml('N'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
			
			#==== Header Anchorage
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_arrival_fondeo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Anchorage:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Campo Arrival Draft
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','fondeo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$tag->setproperty('atributos',$atributos);
			$tag->setproperty('validacion','decimal');
			$tag->setproperty('nulos','N');
			$listado_html 	.= $tag->gethtml();
			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr>\n";
            
			
			

		}	
	elsif (
	   	($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'HEADCLERK'}) ||
	   	($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'WATCHMEN'})  ||
		($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'AGENCY_FEE'})
	   )
		{
			my $v_puerto	= Std::ComboTabla->new($conexionbd->conexion(),'puerto', "isa_puertos WHERE id_estado = 'OK' " , 
														'id_puerto', 'descripcion', '','','');

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_puerto->gethtml('N'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_fecha_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Fecha Desde: ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html	.= $campoaux->gethtml();

			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_fecha_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Fecha Hasta: ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html	.= $campoaux->gethtml();

			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_tipo_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Tipo Carga: ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
			
            $listado_html.="<td>\n";
			#==== Campo Tipo Carga
			my $v_combo_tipo_carga 		= &armocomboTipoCarga('tipo_carga','');
			$listado_html	.= $v_combo_tipo_carga->gethtml();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit__carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Carga (tn) : ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
			
           $listado_html.="<td>\n";
			#==== Campo carpa
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','tn_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html 	.= $tag->gethtml();
			$listado_html.="</td>\n";
			
			$listado_html .= "</tr>\n";

		}	
	elsif ( $obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'HIDROVIA'}  )
	{
		my $v_puerto_desde	= Std::ComboTabla->new($conexionbd->conexion(),'puerto_desde', "isa_puertos WHERE id_estado = 'OK' " , 'id_puerto', 'descripcion', '','','');
		my $v_puerto_hasta	= Std::ComboTabla->new($conexionbd->conexion(),'puerto_hasta', "isa_puertos WHERE id_estado = 'OK' " , 'id_puerto', 'descripcion', '','','');

		$listado_html .= "<tr>\n";

		#==== Detalle de la Columna Puerto Desde
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto_desde');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Puerto desde:');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_desde');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$v_puerto_desde->gethtml('N'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$listado_html .= "</tr><tr>\n";

		#==== Detalle de la Columna Puerto Hasta
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto_hasta');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Puerto hasta:');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_hasta');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$v_puerto_hasta->gethtml('N'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$listado_html .= "</tr><tr>\n";
			
		#==== Header Arrival Draft
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_arrival_draft');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Arrival Draft:');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();
						
		$listado_html.="<td>\n";			
		
		#==== Campo Arrival Draft
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','arrival_draft');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$listado_html 	.= $tag->gethtml();
		##$validaciones.= $campoaux->getvalidacionsubmit();
		$listado_html.="</td>\n";
        $listado_html .= "</tr><tr>\n";
            
		#==== Campo Sailing Draft
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sailing_draft');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Sailing Draft:');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();
			
		$listado_html.="<td>\n";
		
        #==== Campo Sailing Draft
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','sailing_draft');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html 	.= $tag->gethtml();
		$listado_html.="</td>\n";
		$listado_html .= "<tr>\n";
		
		#==== Campo carga
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tn_carga');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Carga:');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();
			
		$listado_html.="<td>\n";
        #==== Campo carpa
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','tn_carga');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html 	.= $tag->gethtml();
		$listado_html.="</td>\n";
		$listado_html .= "<tr>\n";
	
	}elsif ( $obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PORTDUES'}  )
	{
		    $listado_html .= "<tr>\n";

			my $camposform;

			#==== Campo Puerto
			( $camposform->{'id_pais'}, $camposform->{'id_puerto'},
			$camposform->{'id_terminal'},$camposform->{'script_combos'})= 
							 &armoComboPuertosTerminales('AR', 
														 $forminput->getfield('id_puerto'),
														 $forminput->getfield('id_terminal'),
														 'calculos');
			
			$listado_html.=	"<br><br>";
			
			$listado_html.= "<tr><td>Pais:</td><td> ".$camposform->{'id_pais'}."</td></tr>";
			$listado_html.= "<tr><td>Puerto:</td><td> ".$camposform->{'id_puerto'}."</td></tr>";
			$listado_html.= "<tr><td>Terminal:</td><td> ".$camposform->{'id_terminal'}."</td></tr>";
			$listado_html.= $camposform->{'script_combos'};
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_fecha_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Fecha Desde: ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html	.= $campoaux->gethtml();

			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";
			
			#==== Header Fecha Desde
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_fecha_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Fecha Hasta: ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= $tag->gethtml();
							
			$listado_html.="<td>\n";			
		
			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html	.= $campoaux->gethtml();

			##$validaciones.= $campoaux->getvalidacionsubmit();
			$listado_html.="</td>\n";
			$listado_html .= "</tr><tr>\n";

		}
   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

sub Calcular() {
	my $obj_articulo	= shift;
	my $txt_errores		= shift;

    my $listado_html	="";
    my $validaciones	="";
    
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=0>\n";

	my $calculo_item = Ope::Calculos->new($conexionbd->conexion());
	
	$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi 
							--> Calcular ... ' . $obj_articulo->getProperty('id_item'));

	my $query = Std::Query->new($conexionbd->conexion());
	
	my $query_stmt  = "";
	$query_stmt   = "SELECT * "; 
	$query_stmt   .= " FROM  isa_terminales  "; 
	$query_stmt   .= " WHERE id_terminal = '" . $forminput->getfield('id_terminal') . "' "; 
	$query_stmt   .= " ORDER BY descripcion ";
	$Std::Config::debugging_digikol->ShowOnDebug('Query terminales -> ' . $query_stmt  . "<br> ");	
	my $query_rec_terminal= $query->queryrecord($query_stmt);
	
	my $terminal	= $query_rec_terminal->{'descripcion'};
	
	if ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'HIDROVIA'})
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi 
							--> Calcular ... ' .  $Ope::Config::items_especiales->{'HIDROVIA'}  . "<br>");
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto_desde	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_desde'));
			my $obj_puerto_hasta	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_hasta'));

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));

			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');
			$calculo_item->setProperty('id_sucursal',	 	1);

			$calculo_item->setProperty('costa_desde',		$obj_puerto_desde->getProperty('costa'));
			$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));
			$calculo_item->setProperty('seccion_desde',		$obj_puerto_desde->getProperty('toll_section'));
			$calculo_item->setProperty('seccion_hasta',		$obj_puerto_hasta->getProperty('toll_section'));
			$calculo_item->setProperty('puerto_desde',		$obj_puerto_desde->getProperty('id_puerto'));
			$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});
			
			$calculo_item->setProperty('arrival_draft',		$forminput->getfield('arrival_draft'));
			$calculo_item->setProperty('sailing_draft',		$forminput->getfield('sailing_draft'));
			$calculo_item->setProperty('tn_carga',			$forminput->getfield('tn_carga'));
			

			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto desde:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_desde->getProperty('descripcion') . "(" . $obj_puerto_desde->getProperty('toll_section') . ")");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Detalle de la Columna Puerto Hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto hasta:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_hasta->getProperty('descripcion') . "(" . $obj_puerto_hasta->getProperty('toll_section') . ")");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'RIOVIA'})
		{
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto_desde	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_desde'));
			my $obj_puerto_hasta	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_hasta'));

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));

			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');

			$calculo_item->setProperty('costa_desde',		$obj_puerto_desde->getProperty('costa'));
			$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));
			$calculo_item->setProperty('seccion_desde',		$obj_puerto_desde->getProperty('toll_section'));
			$calculo_item->setProperty('seccion_hasta',		$obj_puerto_hasta->getProperty('toll_section'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});

			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto desde:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_desde->getProperty('descripcion') . "(" . $obj_puerto_desde->getProperty('toll_section') . ")");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Detalle de la Columna Puerto Hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto hasta:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_hasta->getProperty('descripcion') . "(" . $obj_puerto_hasta->getProperty('toll_section') . ")");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PORTDUES'})
		{
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('id_puerto'));
			

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));
			$calculo_item->setProperty('id_sucursal', 1);
			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');

			$calculo_item->setProperty('costa',		$obj_puerto->getProperty('costa'));
			#$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));

			$calculo_item->setProperty('id_puerto',		$obj_puerto->getProperty('id_puerto'));
			$calculo_item->setProperty('id_terminal',	$forminput->getfield('id_terminal'));
			
			
			#$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});


			
			my $obj_fecha_entrada = Std::Fecha->new($forminput->getfield('entrada'));
			my $obj_fecha_salida  = Std::Fecha->new($forminput->getfield('salida'));
			
			$calculo_item->setProperty('obj_fecha_desde',	$obj_fecha_entrada);
			$calculo_item->setProperty('obj_fecha_hasta',	$obj_fecha_salida);

			
			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto :');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
			
			#==== Detalle de la Columna Terminal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_terminal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Terminal:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$terminal);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();


		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'})
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug('ope_calculos.cgi 
							--> errores ... ' .  $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'}  . "<br>");
			
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto_desde	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_desde'));
			my $obj_puerto_hasta	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_hasta'));

			$Std::Config::debugging_digikol->ShowOnDebug('costa desde : ' .  $obj_puerto_desde->getProperty('costa')  . "<br>");
			$Std::Config::debugging_digikol->ShowOnDebug('costa hasta : ' .  $obj_puerto_hasta->getProperty('costa')  . "<br>");
			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));

			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');
			$calculo_item->setProperty('id_sucursal',	 	1);

			$calculo_item->setProperty('costa_desde',		$obj_puerto_desde->getProperty('costa'));
			$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));
			$calculo_item->setProperty('puerto_desde',		$obj_puerto_desde->getProperty('id_puerto'));
			$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});
			
			$calculo_item->setProperty('arrival_draft',		$forminput->getfield('arrival_draft'));
			$calculo_item->setProperty('sailing_draft',		$forminput->getfield('sailing_draft'));

			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto desde:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_desde->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Detalle de la Columna Puerto Hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto hasta:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_hasta->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA'})
		{
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto_desde	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_desde'));
			my $obj_puerto_hasta	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto_hasta'));

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));

			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');
			$calculo_item->setProperty('id_sucursal',	 	1);
			
			$calculo_item->setProperty('id_puerto',			$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('costa_desde',		$obj_puerto_desde->getProperty('costa'));
			$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));
			$calculo_item->setProperty('puerto_desde',		$obj_puerto_desde->getProperty('id_puerto'));
			$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});

			$calculo_item->setProperty('arrival_draft',		$forminput->getfield('arrival_draft'));
			$calculo_item->setProperty('sailing_draft',		$forminput->getfield('sailing_draft'));

			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto desde:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_desde');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_desde->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Detalle de la Columna Puerto Hasta
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto hasta:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto_hasta->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_hasta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_PUERTO'})
		{
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto'));
			

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));
			$calculo_item->setProperty('id_sucursal', 1);
			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');

			$calculo_item->setProperty('costa',		$obj_puerto->getProperty('costa'));
			#$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));

			$calculo_item->setProperty('id_puerto',		$obj_puerto->getProperty('id_puerto'));
			#$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});

			$calculo_item->setProperty('arrival_draft',		$forminput->getfield('arrival_draft'));
			$calculo_item->setProperty('sailing_draft',		$forminput->getfield('sailing_draft'));
			
			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto :');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
	elsif ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'ANCHORAGE'})
		{
			
			my $obj_puerto	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto'));
			

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));
			$calculo_item->setProperty('id_sucursal', 1);
			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');

			$calculo_item->setProperty('id_puerto',		$obj_puerto->getProperty('id_puerto'));
			#$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('fondeo',			$forminput->getfield('fondeo'));

			
			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto :');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_total'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}	
	elsif (($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'HEADCLERK'}) ||
		   ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'WATCHMEN'}) ||
		   ($obj_articulo->getProperty('id_item') eq $Ope::Config::items_especiales->{'AGENCY_FEE'}) 
		  )	
		{
			my $prestador_aux = Ope::Prestador->new($conexionbd->conexion());
			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera(1, $obj_articulo->getProperty('id_item'));

			my $obj_puerto	= Ope::Puerto->new($conexionbd->conexion(),$forminput->getfield('puerto'));
			

			### Inicio el Cálculo
			$calculo_item->setProperty('forma_calculo',	 	$obj_articulo->getProperty('forma_calculo'));
			$calculo_item->setProperty('formula',		 	$obj_articulo->getProperty('formula'));
			$calculo_item->setProperty('id_sucursal', 1);
			$calculo_item->setProperty('id_buque',		 	$buque_input);
			$calculo_item->setProperty('id_operacion',	 	'');

			$calculo_item->setProperty('costa',		$obj_puerto->getProperty('costa'));
			#$calculo_item->setProperty('costa_hasta',		$obj_puerto_hasta->getProperty('costa'));

			$calculo_item->setProperty('id_puerto',		$obj_puerto->getProperty('id_puerto'));
			#$calculo_item->setProperty('puerto_hasta',		$obj_puerto_hasta->getProperty('id_puerto'));

			$calculo_item->setProperty('id_item',		 	$obj_articulo->getProperty('id_item'));
			$calculo_item->setProperty('desc_item',		 	$obj_articulo->getProperty('desc_item'));
			$calculo_item->setProperty('cant_a_calcular',	$obj_articulo->getProperty('cant_x_default'));

			$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
			$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
			$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});

			$calculo_item->setProperty('arrival_draft',		$forminput->getfield('arrival_draft'));
			$calculo_item->setProperty('sailing_draft',		$forminput->getfield('sailing_draft'));
			
			my $obj_fecha_entrada = Std::Fecha->new($forminput->getfield('entrada'));
			my $obj_fecha_salida  = Std::Fecha->new($forminput->getfield('salida'));
			
			$calculo_item->setProperty('obj_fecha_desde',	$obj_fecha_entrada);
			$calculo_item->setProperty('obj_fecha_hasta',	$obj_fecha_salida);
			
			$calculo_item->setProperty('tipo_carga'	, $forminput->getfield('tipo_carga')	);
			$calculo_item->setProperty('tn_carga'	, $forminput->getfield('tn_carga')	);
						
			
			$calculo_item->Calcular();

		    $listado_html .= "<tr>\n";

			#==== Detalle de la Columna Puerto Desde
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Puerto :');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$obj_puerto->getProperty('descripcion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Importe
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Importe:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $numero = Std::Numero->new($calculo_item->getProperty('precio_unitario'));

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$numero->FormatoNumero('MONEDA'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";

			#==== Traces =============================
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Traces:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $trace_content = $calculo_item->getProperty('traces');
			
			if ($calculo_item->getProperty('errores'))
			{
				$trace_content = 'No hay algoritmo de cálculo o parámetros definidos para el puerto/terminal/item seleccionado.';
				##$listado_html.=	"<br>Se han Producido Errores al calcular: <br>";
				##$listado_html.=	$calculo_item->getProperty('txt_errores') . "<br>";
			}
			my $traces = Std::HTMLObject->new();
			$traces->setproperty('tipo','textarea');
			$traces->setproperty('name','traces');
			$traces->setproperty('content',$trace_content);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$atributos->{'rows'}='8';
			$traces->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_traces');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$traces->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		    $listado_html .= "</tr><tr>\n";
		}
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
	elsif ($nextaction eq "edit")
		{
			 if (!($buque_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Buque.<br>\n";
				 $nextaction = 'select';
			 	}

			 if (!($articulo_input))
			 	{
				 $txt_errores .= "Debe Seleccionar un Artículo.<br>\n";
				 $nextaction = 'articulos';
			 	}
		}

   return $nextaction, $txt_errores;
}


sub ArmoTablaPuertos () {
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

	#==== Header de la Columna Bonificación
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_bonificacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Bonificación a ISA');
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

		if (!($txt_errores))
			{
				#===========================================
				# Traigo Prestador del Item
				#===========================================
				my $prestador	= Ope::Prestador->new($conexionbd->conexion());
				my $datos_prestador	= $prestador->getPrestador($id_puerto,$obj_articulo->getProperty('id_item'),1, $proveedor);

				$precio = $datos_prestador->{'precio_unitario'};
				$bonificacion	= $datos_prestador->{'bonificacion_isa'};
				$default = $datos_prestador->{'prestador_default'};
			}

        $listado_html .= "<tr>\n";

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

		#==== Detalle de la Columna Bonificación
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','bonificacion_' . $id_puerto);
		$campoaux->setproperty('value',$bonificacion);
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='5';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','porcentaje');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content.=$campoaux->gethtml() . " %";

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

sub ArmoComboArticulos {

	#===========================================
	# Traigo Artículos
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  isa_items.id_item				 	as id_item, ";
	$queryst.="  isa_items.descripcion			 	as desc_item ";
	$queryst.=" FROM isa_items ";
	$queryst.=" WHERE isa_items.id_estado		= 'OK' ";
	##$queryst.="   AND isa_items.forma_calculo	= 'SI' ";
	$queryst.="   AND isa_items.calcula_x_default	= 'S' ";
	$queryst.="   AND isa_items.id_sucursal		= 1 ";
	$queryst.="  ORDER BY orden_impresion asc ";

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

sub armocomboTipoCarga{
	my $tipo_carga	    = shift;
	my $tipo_selected 	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = "D";}
		
	my $combotipocarga= Std::ComboOpciones->new($tipo_carga,$tipo_selected);
	
	$combotipocarga->addopcion('D','Dry');
	$combotipocarga->addopcion('L','Liquid');
	$combotipocarga->addopcion('F','Fertilizer');
	
	return $combotipocarga;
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

sub armoComboPuertosTerminales {
	my $pais_selected		= shift;
	my $puerto_selected		= shift;
	my $terminal_selected	= shift;
	my $v_form				= shift;				
	
	#===== PAISES
    
    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "  SELECT * "; 
    $query_stmt   .= " FROM  isa_paises p ";
	$query_stmt   .= " WHERE  EXISTS ( select 1 from isa_puertos where id_pais = p.id_pais ) ";
    $query_stmt   .= " ORDER BY nombre ";

    $query->querymultiple($query_stmt);
        
    my $filas_paises	=$query->getfilas();
    my $cantfilas_paises=$query->getcantfilas();

	if ($pais_selected eq "")
		{$pais_selected = $filas_paises->[0]{'id_pais'};}
		
	my $txt_combopais="";
	my $txt_combopuertos="";
	my $txt_java="";
	my $txt_comboterminal="";

	##===== Inicializo Combos
	$txt_combopais		.="<SELECT name=\"id_pais\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combopuertos	.="<SELECT name=\"id_puerto\" onChange=\"redirectPuerto(this.options.selectedIndex)\">\n";
	$txt_comboterminal	.="<SELECT name=\"id_terminal\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $v_form . ".id_pais.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
	
	$txt_java.="	var groupsPuertos=document." . $v_form . ".id_puerto.options.length\n";
	$txt_java.="	var groupPuerto=new Array(groupsPuertos)\n";
	$txt_java.="	for (i=0; i<groupsPuertos; i++)\n";
	$txt_java.="	groupPuerto[i]=new Array()\n";
			        			
    for (my $indice_pais=0; $indice_pais<$cantfilas_paises; $indice_pais++) {
   			
   			if ($filas_paises->[$indice_pais]{'id_pais'} eq $pais_selected)
   				{
   					$txt_combopais.="<option value=\"" . $filas_paises->[$indice_pais]{'id_pais'} . "\" selected>" . 
														 $filas_paises->[$indice_pais]{'nombre'} . "</option>\n";
		
					if (!$puerto_selected)
		   			 	{
								$txt_combopuertos	.="<option value=\"0\" selected>Port Unkown</option>\n";
								$txt_comboterminal	.="<option value=\"0\" selected>Terminal Unkown</option>\n";
						}
		  			else 
		       			{
							 my $query_stmt  = "";
							$query_stmt   = "  SELECT * "; 
							$query_stmt   .= " FROM  isa_puertos  "; 
							$query_stmt   .= " WHERE id_pais   = '" . $pais_selected . "' "; 
							$query_stmt   .= "   AND id_puerto = '" . $puerto_selected . "' "; 
							$query_stmt   .= "   AND id_estado = 'OK' "; 
							$query_stmt   .= " ORDER BY descripcion ";
		
							$Std::Config::debugging_digikol->ShowOnDebug('Query ISA Puerto selected -> ' . $query_stmt . "<br> ");
							my $query_rec_puerto= $query->queryrecord($query_stmt);
								
							$txt_combopuertos	.="<option value=\"" . $query_rec_puerto->{'id_puerto'} . "\" selected>" . 
														$query_rec_puerto->{'descripcion'} . "</option>\n";
							if (!$terminal_selected)
							{		
								$txt_comboterminal	.="<option value=\"0\">Terminal Unkown</option>\n";
							}
							else {
							
								my $query_stmt  = "";
								$query_stmt   = "SELECT * "; 
								$query_stmt   .= " FROM  isa_terminales  "; 
								$query_stmt   .= " WHERE id_puerto = '" . $puerto_selected . "' "; 
								$query_stmt   .= "  AND id_terminal = '" . $terminal_selected . "' "; 
								$query_stmt   .= " ORDER BY descripcion ";
								$Std::Config::debugging_digikol->ShowOnDebug('Query terminales -> ' . $query_stmt  . "<br> ");	
								my $query_rec_terminal= $query->queryrecord($query_stmt);
								
								$txt_comboterminal	.="<option value=\"" . $query_rec_terminal->{'id_terminal'} . "\" selected>" . 
														$query_rec_terminal->{'descripcion'} . "</option>\n";
							
							
							
							}
						}
   				}
   			else
	   			{	
						$txt_combopais.="<option value=\"$filas_paises->[$indice_pais]{'id_pais'}\">$filas_paises->[$indice_pais]{'nombre'} </option>\n";
				}

					
			 my $query_stmt  = "";
		    $query_stmt   = "  SELECT * "; 
		    $query_stmt   .= " FROM  isa_puertos  "; 
		    $query_stmt   .= " WHERE id_pais = '" . $filas_paises->[$indice_pais]{'id_pais'} . "' "; 
			$query_stmt   .= "   AND id_estado = 'OK' ";
		    $query_stmt   .= " ORDER BY descripcion ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Query ISA Puertos -> ' . $query_stmt . "<br> ");
		    $query->querymultiple($query_stmt);
		        
		    my $filas_puertos		=$query->getfilas();
		    my $cantfilas_puertos	=$query->getcantfilas();
			
			$txt_java.="group[" . $indice_pais . "][0]=new Option(\"Port Unkown\",\"0\")\n";
			
			for (my $indice_puerto=0; $indice_puerto<$cantfilas_puertos; $indice_puerto++) {
			
	   			if ($filas_paises->[$indice_pais]{'id_pais'} eq $pais_selected)
    	    		{
    	    		    	    			
					 if ($filas_puertos->[$indice_puerto]{'id_puerto'} eq $puerto_selected)
        			 	{$txt_combopuertos.="<option value=\"" . 
									$filas_puertos->[$indice_puerto]{'id_puerto'} . "\" selected>" . 
									$filas_puertos->[$indice_puerto]{'descripcion'} . "</option>\n";
						}
        			 else
	        			{    $txt_combopuertos.="<option value=\"" .
										$filas_puertos->[$indice_puerto]{'id_puerto'} . "\">" . 
										$filas_puertos->[$indice_puerto]{'descripcion'} . "</option>\n";
						}
    	    		}
    	    	#$Std::Config::debugging_digikol->ShowOnDebug('indice Pais -> ' . $indice_pais . " e indice puerto " . $indice_puerto . "<br> ");	        		        		
			 	$txt_java.="group[$indice_pais][$indice_puerto+1]=new Option(\"$filas_puertos->[$indice_puerto]{'descripcion'} \",\"$filas_puertos->[$indice_puerto]{'id_puerto'}\")\n";
		    
			
				my $query_stmt  = "";
				$query_stmt   = "SELECT * "; 
				$query_stmt   .= " FROM  isa_terminales  "; 
				$query_stmt   .= " WHERE id_puerto = '" . $filas_puertos->[$indice_puerto]{'id_puerto'} . "' "; 
				$query_stmt   .= " ORDER BY descripcion ";
				##$Std::Config::debugging_digikol->ShowOnDebug('Query terminales -> ' . $query_stmt  . "<br> ");	
				##$Std::Config::debugging_digikol->ShowOnDebug('Puerto -> ' . $filas_puertos->[$indice_puerto]{'descripcion'} . "<br> ");	
				$query->querymultiple($query_stmt);
					
				my $filas_terminales=$query->getfilas();
				my $cantfilas_terminales=$query->getcantfilas();

				$txt_java.="groupPuerto[" . $indice_puerto . "][0]=new Option(\"Terminal Unkown\",\"0\")\n";
								
				for (my $indice_terminal=0; $indice_terminal<$cantfilas_terminales; $indice_terminal++) {
				
					if ($filas_puertos->[$indice_puerto]{'id_puerto'} eq $puerto_selected)
						{
						
						 if ($filas_terminales->[$indice_terminal]{'id_terminal'} eq $terminal_selected)
							{$txt_comboterminal.="<option value=\"" . 
										$filas_terminales->[$indice_terminal]{'id_terminal'} . "\" selected>" . 
										$filas_terminales->[$indice_terminal]{'descripcion'} . "</option>\n";}
						 else
							{$txt_comboterminal.="<option value=\"" . 
										$filas_terminales->[$indice_terminal]{'id_terminal'} . "\">" . 
										$filas_terminales->[$indice_terminal]{'descripcion'} . "</option>\n";
							}
						}
					##$Std::Config::debugging_digikol->ShowOnDebug('Terminal -> ' . $filas_terminales->[$indice_terminal]{'descripcion'} . "<br> ");									
					$txt_java.="groupPuerto[$indice_puerto][$indice_terminal+1]=new Option(\"$filas_terminales->[$indice_terminal]{'descripcion'}\",\"$filas_terminales->[$indice_terminal]{'id_terminal'} \")\n";
				}
			}	
    }
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Pais -> ' . $txt_combopais . "<br> ");     
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Puertos -> ' . $txt_combopuertos . "<br> ");  
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Terminales -> ' . $txt_comboterminal . "<br> ");  
	$txt_combopais.="</SELECT>\n";
	$txt_combopuertos.="</SELECT>\n";
	$txt_comboterminal.="</SELECT>\n";

	$txt_java.="var tempPais=document." . $v_form . ".id_puerto\n";
	##$txt_java.="var tempPais=document." . $v_form . ".id_pais\n";

	
	$txt_java.="	function redirect(x){\n";
	#$txt_java.="	   alert ( \"Valor de group x:\" + x ) \n";
 	$txt_java.="	   for (m=tempPais.options.length-1;m>0;m--)\n";
	$txt_java.="	      tempPais.options[m]=null\n";
	#$txt_java.="	      alert ( \"Valor de length:\" + group[x].length ) \n";
	$txt_java.="	   for (i=0;i<group[x].length;i++){\n";
	$txt_java.="	      tempPais.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	#$txt_java.="	      alert ( \"Valor de group:\" + group[x][i].value ) \n";
	$txt_java.="	   }\n";
	$txt_java.="	   tempPais.options[0].selected=true\n";
	$txt_java.="	}\n";
	
	$txt_java.="var tempPuerto=document." . $v_form . ".id_terminal\n";
	
	$txt_java.="	function redirectPuerto(x){\n";
	#$txt_java.="		alert ( \"Valor de x puerto:\" + x ) \n";
	$txt_java.="	  for (m=tempPuerto.options.length-1;m>0;m--)\n";
	$txt_java.="	     tempPuerto.options[m]=null\n";
	$txt_java.="	  for (i=0;i<groupPuerto[x-1].length;i++){\n";
	$txt_java.="	     tempPuerto.options[i]=new Option(groupPuerto[x-1][i].text,groupPuerto[x-1][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	tempPuerto.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combopais, $txt_combopuertos, $txt_comboterminal,  $txt_java);
}

1;
