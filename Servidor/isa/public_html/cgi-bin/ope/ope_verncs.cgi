#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;

use lib qw(/Servidor/isa/modulos/);

use CGI;
use Std::Config;
use Std::Query;
use Ope::Operacion;
use Tango::Recibo;
use Tango::NC;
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
use Std::HTMLObject;

#print "Content-type: text/html\n\n";


my $conexionbd = Std::BD->conecto(); 
#

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
#
my $id_programa="lisncsproveexope";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $tipo_input			= $param->getparam("tipo");
#my $action				= $param->getparam("action");

###########################################
# Main
###########################################
my $camposform;
my $pantalla = "";

if ($id_operacion_input)
{
	my $tempform = Std::Template->new();
	$tempform->setruta($Ope::Config::formconsultancs);
	$tempform->setheaderhtml(0);

	$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
	$Std::Config::debugging_digikol->ShowOnDebug('Antes de llamar a funcion ver....<br>');

	##$camposform->{'tabla'}	= &VerNCS($id_operacion_input);
	my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $id_operacion_input);
	$Std::Config::debugging_digikol->ShowOnDebug('Cargué operacion....<br>');
	$camposform->{'tabla'}	= $operacionaux->VerNCS($tipo_input, $permisos, $id_programa);

	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();
} else {
	$pantalla	= "No puede ejecutarse este listado. Ejecutelo desde la operación!. <br>";
}
	
my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

if ( $id_operacion_input )
{
	$mensaje->settemplate($Std::Config::templatehelppopup);
}	
	    	
	    
$mensaje->settitulo('Listados de Comprobantes');
$mensaje->setcuerpo($pantalla);
$mensaje->mostrar();


	
exit 1;

  
###########################################
# Rutinas
###########################################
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

# sub VerNCS(){


	# my $id_operacion_input 	= shift;
	
	# my $query	= Std::Query->new($conexionbd->conexion());
	
	
	# my $queryst = "";
	# $queryst.=" SELECT  T_COMP, N_COMP, COD_PROVEE ,desc_proveedor, T_COMP_CAN, N_COMP_CAN, importe";
	# $queryst.=" FROM ComprobantesNCsProveexOpe($id_operacion_input) ";
    	###print F_TOTOPS "Arme Consulta " . $queryst . " .. \n"; 

	# my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	# $queryoperaciones->querymultiple($queryst);
	# my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	# my $cantoperaciones	= $queryoperaciones->getcantfilas();
	
	# my $id_operacion_ant    = -1;
	
	# my $tot_importe	= 0;

    # my $listado_html	="";

    # $listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width = \"95%\">\n";

    ##==== Header de la Columna Tipo Comp Fact
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comp_provee');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Comprobante');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	 ##==== Header de la Columna Proveedor
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_proveedor');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Descripción.Proveedor');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	 ##==== Header de la Columna Tipo Comprobante
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comprobante');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','N/C');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	
	 ##==== Header de la Columna Importe
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_cant');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Importe');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();
	
	 ##==== Header de la Columna Acciones
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_acciones');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Acciones');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();
	
 # $Std::Config::debugging_digikol->ShowOnDebug('En ver...antes del detalle <br>');
	
	# for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	# {
      
	  # $listado_html .= "<tr>\n";

		 ##==== Acumulo Totalizadores
		# $tot_importe+= $arreglooperaciones->[$x_ops]{'importe'};

   		 ##==== Detalle de la Columna FACTURA PROVEEDOR
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipoprov_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arreglooperaciones->[$x_ops]{'T_COMP'} . "." . $arreglooperaciones->[$x_ops]{'N_COMP'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		 ##==== Detalle de la Columna Proveedor
	   	# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('content',$arreglooperaciones->[$x_ops]{'desc_proveedor'});
		# my $atributos=undef;
		
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


		 ##==== Detalle de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arreglooperaciones->[$x_ops]{'T_COMP_CAN'} . "." . $arreglooperaciones->[$x_ops]{'N_COMP_CAN'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		
		 ##==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($arreglooperaciones->[$x_ops]{'importe'});
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
		
		 ##==== Detalle de la Columna Acciones
		# my $ncaux		= Tango::NC->new( $conexionbd->conexion());
		# $ncaux->setProperty('T_COMP'		, $arreglooperaciones->[$x_ops]{'T_COMP_CAN'});
		# $ncaux->setProperty('N_COMP'		, $arreglooperaciones->[$x_ops]{'N_COMP_CAN'});
		# $ncaux->setProperty('COD_PROVEE'	, $arreglooperaciones->[$x_ops]{'COD_PROVEE'});
		
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','acciones_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('content',$ncaux->getBotonera());
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

	    # print $arreglooperaciones->[$x_operaciones]{'T_COMP'} .  "| " . $arreglooperaciones->[$x_operaciones]{'N_COMP'} 
				 # . "| " . $arreglooperaciones->[$x_operaciones]{'desc_proveedor'}
				 # .  "| " . $arreglooperaciones->[$x_operaciones]{'T_COMP_CAN'}
				 # . "| " . $arreglooperaciones->[$x_operaciones]{'N_COMP_CAN'}
				# . "| " . $arreglooperaciones->[$x_operaciones]{'importe'}
				# . "| " .  " \n <br>" ;  
   #==== Verifico si no hay comprobantes
   # if ( $cantoperaciones == 0)
   	# {
		 ##==== OPeración sin ops
	   # $listado_html .= "<tr>\n";

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','no_hay_comprobantes');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content','Esta Operación no tiene N/Cs asociadas.');
		# my $atributos=undef;
		# $atributos->{'colspan'}='5';
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
   	# }
   # else
	 # {
        # $listado_html .= "<tr>\n";

   		 ##==== Detalle de la Columna Tipo FAC proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipo_fac_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','Total');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		 ##==== Pie de la Columna Proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		 ##==== Pie de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		 ##==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($tot_importe);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
		
		 ##==== Pie de la Columna Acciones
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','acciones_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

   # $listado_html .= "</table>\n";

   # return $listado_html;
				
  ##Fin $id_operacion_ant
			
	
# }

1;
